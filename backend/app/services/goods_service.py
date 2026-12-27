from sqlalchemy.orm import Session

from app.dao import goods_dao
from app.models import Goods, CartItem, OrderItem
from app.schemas.goods import GoodsCreate, GoodsUpdate
from app.core.constants import GoodsStatus
from app.utils.exceptions import BizException, ErrorCode
from app.utils.log_util import write_operation_log


def _validate_status(status: str) -> None:
    if status not in (GoodsStatus.ON, GoodsStatus.OFF):
        raise BizException(ErrorCode.BAD_REQUEST, "商品状态只能为 on(上架) 或 off(下架)")


def _validate_price_stock(price, stock) -> None:
    if price is not None and price < 0:
        raise BizException(ErrorCode.GOODS_PRICE_NEGATIVE, "商品单价不能为负数")
    if stock is not None and stock < 0:
        raise BizException(ErrorCode.GOODS_STOCK_NEGATIVE, "商品库存不能为负数")


def get_goods_or_404(db: Session, goods_id: int) -> Goods:
    goods = goods_dao.get_by_id(db, goods_id)
    if not goods:
        raise BizException(ErrorCode.GOODS_NOT_FOUND, f"商品不存在，编号：{goods_id}")
    return goods


def list_goods(db, name=None, category=None, status=None, page=1, page_size=10, only_on_shelf=False):
    if only_on_shelf:
        status = GoodsStatus.ON
    return goods_dao.list_page(db, name, category, status, page, page_size)


def get_goods_detail(db, goods_id, is_admin=False):
    goods = get_goods_or_404(db, goods_id)
    if not is_admin and goods.status != GoodsStatus.ON:
        raise BizException(ErrorCode.GOODS_OFF_SHELF, "商品已下架，无法查看")
    return goods


def create_goods(db: Session, payload: GoodsCreate, username: str) -> Goods:
    _validate_status(payload.status)
    _validate_price_stock(payload.price, payload.stock)
    goods = goods_dao.create(db, **payload.model_dump())
    write_operation_log(db, "create_goods", f"商品:{goods.name}(id={goods.id})", username)
    return goods


def update_goods(db: Session, goods_id: int, payload: GoodsUpdate, username: str) -> Goods:
    goods = get_goods_or_404(db, goods_id)
    data = payload.model_dump(exclude_unset=True)
    if "status" in data:
        _validate_status(data["status"])
    if "price" in data or "stock" in data:
        _validate_price_stock(data.get("price"), data.get("stock"))
    goods = goods_dao.update_fields(db, goods, data)
    write_operation_log(db, "update_goods", f"商品:{goods.name}(id={goods.id})", username)
    return goods


def delete_goods(db: Session, goods_id: int, username: str) -> None:
    goods = get_goods_or_404(db, goods_id)
    if db.query(CartItem).filter(CartItem.goods_id == goods_id).first():
        raise BizException(ErrorCode.GOODS_REFERENCED_BY_CART, "该商品已被购物车引用，禁止删除")
    if db.query(OrderItem).filter(OrderItem.goods_id == goods_id).first():
        raise BizException(ErrorCode.GOODS_REFERENCED_BY_ORDER, "该商品已被订单引用，禁止删除")
    goods_name = goods.name
    goods_dao.delete(db, goods)
    write_operation_log(db, "delete_goods", f"商品:{goods_name}(id={goods_id})", username)


def toggle_status(db: Session, goods_id: int, status: str, username: str) -> Goods:
    goods = get_goods_or_404(db, goods_id)
    _validate_status(status)
    goods.status = status
    db.commit()
    db.refresh(goods)
    label = "上架" if status == GoodsStatus.ON else "下架"
    write_operation_log(db, "toggle_goods_status", f"商品:{goods.name}(id={goods.id}) {label}", username)
    return goods
