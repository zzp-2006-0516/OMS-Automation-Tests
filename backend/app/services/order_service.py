import random
from datetime import datetime

from sqlalchemy.orm import Session

from app.dao import order_dao, cart_dao, goods_dao
from app.models import Order, OrderItem
from app.core.constants import OrderStatus, GoodsStatus
from app.utils.exceptions import BizException, ErrorCode
from app.utils.log_util import write_operation_log


def _generate_order_no(db: Session | None = None) -> str:
    """生成订单号。

    使用「秒级时间戳 + 微秒 + 6 位随机数」降低并发碰撞概率；传入 db 时
    额外做唯一性校验并重试，彻底避免极速连续下单触发 order_no 唯一键冲突。
    """
    for _ in range(10):
        now = datetime.now()
        candidate = "ORD" + now.strftime("%Y%m%d%H%M%S%f") + str(random.randint(100000, 999999))
        if db is None or not order_dao.get_by_order_no(db, candidate):
            return candidate
    # 理论上不可达：极端情况下退化为 UUID，保证唯一
    import uuid
    return "ORD" + uuid.uuid4().hex.upper()


def _serialize(order: Order, include_items: bool = True) -> dict:
    data = {
        "id": order.id,
        "order_no": order.order_no,
        "user_id": order.user_id,
        "username": order.user.username if order.user else None,
        "total_amount": order.total_amount,
        "status": order.status,
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "updated_at": order.updated_at.isoformat() if order.updated_at else None,
        "items": [],
    }
    if include_items:
        data["items"] = [
            {
                "id": it.id,
                "order_id": it.order_id,
                "goods_id": it.goods_id,
                "goods_name": it.goods_name,
                "price": it.price,
                "quantity": it.quantity,
                "subtotal": it.subtotal,
            }
            for it in order.items
        ]
    return data


def create_order(db: Session, user_id: int, cart_item_ids: list[int], username: str) -> dict:
    if not cart_item_ids:
        raise BizException(ErrorCode.ORDER_NO_SELECTED, "请先勾选要下单的购物车商品")

    cart_items = cart_dao.list_by_ids(db, user_id, cart_item_ids)
    if not cart_items:
        raise BizException(ErrorCode.ORDER_NO_SELECTED, "未找到勾选的购物车商品")

    # 生成订单瞬间再次校验库存与上下架
    insufficient = []
    for ci in cart_items:
        goods = ci.goods
        if goods.status != GoodsStatus.ON:
            db.rollback()
            raise BizException(
                ErrorCode.ORDER_STOCK_INSUFFICIENT,
                f"商品【{goods.name}】已下架，无法下单",
            )
        if ci.quantity > goods.stock:
            insufficient.append(f"{goods.name}(需求{ci.quantity}/库存{goods.stock})")
    if insufficient:
        db.rollback()
        raise BizException(
            ErrorCode.ORDER_STOCK_INSUFFICIENT,
            "库存不足，无法下单：" + "；".join(insufficient),
        )

    try:
        total = 0.0
        order_items = []
        for ci in cart_items:
            goods = ci.goods
            subtotal = round(goods.price * ci.quantity, 2)
            total += subtotal
            order_items.append(
                OrderItem(
                    goods_id=goods.id,
                    goods_name=goods.name,
                    price=goods.price,
                    quantity=ci.quantity,
                    subtotal=subtotal,
                )
            )
            goods.stock -= ci.quantity  # 锁定/扣减库存

        order = Order(
            order_no=_generate_order_no(db),
            user_id=user_id,
            total_amount=round(total, 2),
            status=OrderStatus.PENDING_PAID,
            items=order_items,
        )
        db.add(order)

        # 清空已下单的购物车记录
        for ci in cart_items:
            db.delete(ci)

        db.commit()
        db.refresh(order)
    except BizException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise BizException(ErrorCode.SERVER_ERROR, f"创建订单失败：{e}")

    write_operation_log(
        db, "create_order", f"订单:{order.order_no} 金额:{order.total_amount}", username
    )
    return _serialize(order)


def _get_owned_order(db: Session, order_id: int, user_id: int, is_admin: bool) -> Order:
    order = order_dao.get_by_id(db, order_id)
    if not order:
        raise BizException(ErrorCode.ORDER_NOT_FOUND, f"订单不存在，编号：{order_id}")
    if not is_admin and order.user_id != user_id:
        raise BizException(ErrorCode.ORDER_FORBIDDEN, "无权查看该订单")
    return order


def cancel_order(db: Session, order_id: int, user_id: int, is_admin: bool, username: str) -> dict:
    order = _get_owned_order(db, order_id, user_id, is_admin)
    if order.status != OrderStatus.PENDING_PAID:
        raise BizException(ErrorCode.ORDER_CANNOT_CANCEL, "仅待付款订单可以取消")
    # 归还库存
    for it in order.items:
        goods = goods_dao.get_by_id(db, it.goods_id)
        if goods:
            goods.stock += it.quantity
    order.status = OrderStatus.CANCELLED
    db.commit()
    db.refresh(order)
    write_operation_log(db, "cancel_order", f"订单:{order.order_no}", username)
    return _serialize(order)


def mark_completed(db: Session, order_id: int, username: str) -> dict:
    order = order_dao.get_by_id(db, order_id)
    if not order:
        raise BizException(ErrorCode.ORDER_NOT_FOUND, f"订单不存在，编号：{order_id}")
    if order.status != OrderStatus.PAID:
        raise BizException(ErrorCode.ORDER_CANNOT_COMPLETE, "仅已付款订单可标记为已完成")
    order.status = OrderStatus.COMPLETED
    db.commit()
    db.refresh(order)
    write_operation_log(db, "complete_order", f"订单:{order.order_no}", username)
    return _serialize(order)


def pay_order(db: Session, order_id: int, user_id: int, is_admin: bool, username: str) -> dict:
    """将待付款订单标记为已付款（模拟支付，便于测试多种状态流转）。"""
    order = _get_owned_order(db, order_id, user_id, is_admin)
    if order.status != OrderStatus.PENDING_PAID:
        raise BizException(ErrorCode.ORDER_CANNOT_COMPLETE, "仅待付款订单可以付款")
    order.status = OrderStatus.PAID
    db.commit()
    db.refresh(order)
    write_operation_log(db, "pay_order", f"订单:{order.order_no}", username)
    return _serialize(order)


def list_user_orders(db, user_id, status=None, page=1, page_size=10):
    items, total = order_dao.list_user_orders(db, user_id, status, page, page_size)
    return [_serialize(i, include_items=False) for i in items], total


def list_all_orders(db, order_no=None, status=None, username=None, page=1, page_size=10):
    items, total = order_dao.list_all_orders(db, order_no, status, username, page, page_size)
    return [_serialize(i, include_items=False) for i in items], total


def get_order_detail(db, order_id, user_id, is_admin):
    order = _get_owned_order(db, order_id, user_id, is_admin)
    return _serialize(order, include_items=True)
