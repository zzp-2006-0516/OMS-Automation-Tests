from sqlalchemy.orm import Session

from app.dao import cart_dao, goods_dao
from app.models import CartItem
from app.schemas.goods import GoodsOut
from app.core.constants import GoodsStatus
from app.utils.exceptions import BizException, ErrorCode
from app.utils.log_util import write_operation_log


def _check_qty(goods, quantity: int) -> None:
    if goods.status != GoodsStatus.ON:
        raise BizException(ErrorCode.CART_GOODS_OFF_SHELF, "商品已下架，无法加入购物车")
    if quantity < 1:
        raise BizException(ErrorCode.CART_QTY_INVALID, "购买数量不能小于 1")
    if quantity > goods.stock:
        raise BizException(
            ErrorCode.CART_QTY_OVER_STOCK,
            f"购买数量不能超过商品库存（当前库存：{goods.stock}）",
        )


def _serialize(item: CartItem) -> dict:
    return {
        "id": item.id,
        "user_id": item.user_id,
        "goods_id": item.goods_id,
        "quantity": item.quantity,
        "selected": item.selected,
        "goods": GoodsOut.model_validate(item.goods).model_dump(),
    }


def list_cart(db: Session, user_id: int, page: int = 1, page_size: int = 10):
    items, total = cart_dao.list_page(db, user_id, page, page_size)
    return [_serialize(i) for i in items], total


def add_to_cart(db: Session, user_id: int, goods_id: int, quantity: int, username: str) -> dict:
    goods = goods_dao.get_by_id(db, goods_id)
    if not goods:
        raise BizException(ErrorCode.CART_GOODS_NOT_EXIST, f"商品不存在，编号：{goods_id}")
    _check_qty(goods, quantity)
    existing = cart_dao.get_by_user_and_goods(db, user_id, goods_id)
    if existing:
        new_qty = existing.quantity + quantity
        if new_qty > goods.stock:
            raise BizException(
                ErrorCode.CART_QTY_OVER_STOCK,
                f"购物车中该商品数量合计不能超过库存（当前库存：{goods.stock}，已有：{existing.quantity}）",
            )
        existing.quantity = new_qty
        db.commit()
        db.refresh(existing)
        item = existing
    else:
        item = cart_dao.create(db, user_id, goods_id, quantity)
    write_operation_log(
        db, "add_to_cart", f"商品:{goods.name}(id={goods_id}) 数量:{item.quantity}", username
    )
    return _serialize(item)


def update_quantity(db: Session, cart_id: int, user_id: int, quantity: int, username: str) -> dict:
    item = cart_dao.get_by_id(db, cart_id)
    if not item or item.user_id != user_id:
        raise BizException(ErrorCode.CART_ITEM_NOT_FOUND, "购物车记录不存在或无权操作")
    goods = item.goods
    _check_qty(goods, quantity)
    item.quantity = quantity
    db.commit()
    db.refresh(item)
    write_operation_log(
        db, "update_cart_qty", f"商品:{goods.name}(id={item.goods_id}) 数量:{quantity}", username
    )
    return _serialize(item)


def delete_item(db: Session, cart_id: int, user_id: int, username: str) -> None:
    item = cart_dao.get_by_id(db, cart_id)
    if not item or item.user_id != user_id:
        raise BizException(ErrorCode.CART_ITEM_NOT_FOUND, "购物车记录不存在或无权操作")
    goods_name = item.goods.name
    cart_dao.delete(db, item)
    write_operation_log(db, "delete_cart_item", f"商品:{goods_name}(cart_id={cart_id})", username)


def batch_delete(db: Session, ids: list[int], user_id: int, username: str) -> int:
    items = cart_dao.list_by_ids(db, user_id, ids)
    if not items:
        raise BizException(ErrorCode.CART_ITEM_NOT_FOUND, "未找到可删除的购物车记录")
    count = 0
    for it in items:
        db.delete(it)
        count += 1
    db.commit()
    write_operation_log(db, "batch_delete_cart", f"删除 {count} 条购物车记录", username)
    return count


def select_item(db: Session, cart_id: int, user_id: int, selected: bool, username: str) -> dict:
    item = cart_dao.get_by_id(db, cart_id)
    if not item or item.user_id != user_id:
        raise BizException(ErrorCode.CART_ITEM_NOT_FOUND, "购物车记录不存在或无权操作")
    item.selected = selected
    db.commit()
    db.refresh(item)
    action = "select_cart_item" if selected else "unselect_cart_item"
    write_operation_log(
        db, action, f"商品:{item.goods.name}(cart_id={cart_id}) 勾选:{selected}", username
    )
    return _serialize(item)
