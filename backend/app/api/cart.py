from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user
from app.models import User
from app.schemas.cart import (
    CartAddRequest, CartUpdateQtyRequest, CartBatchDeleteRequest, CartSelectRequest,
)
from app.services import cart_service
from app.utils.response import success_response, page_response

router = APIRouter()


@router.get("", summary="购物车列表（分页）")
def list_cart(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items, total = cart_service.list_cart(db, current_user.id, page, page_size)
    return page_response(items, total, page, page_size)


@router.post("", summary="加入购物车")
def add_to_cart(
    payload: CartAddRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = cart_service.add_to_cart(db, current_user.id, payload.goods_id, payload.quantity, current_user.username)
    return success_response(item, "已加入购物车")


@router.put("/{cart_id}/quantity", summary="修改购物车商品数量")
def update_quantity(
    cart_id: int,
    payload: CartUpdateQtyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = cart_service.update_quantity(db, cart_id, current_user.id, payload.quantity, current_user.username)
    return success_response(item, "数量已更新")


@router.delete("/{cart_id}", summary="删除单条购物车记录")
def delete_item(
    cart_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart_service.delete_item(db, cart_id, current_user.id, current_user.username)
    return success_response(None, "删除成功")


@router.delete("", summary="批量删除购物车记录")
def batch_delete(
    payload: CartBatchDeleteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = cart_service.batch_delete(db, payload.ids, current_user.id, current_user.username)
    return success_response({"deleted": count}, f"已删除 {count} 条记录")


@router.patch("/{cart_id}/selected", summary="勾选/取消勾选购物车商品")
def select_item(
    cart_id: int,
    payload: CartSelectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    item = cart_service.select_item(db, cart_id, current_user.id, payload.selected, current_user.username)
    return success_response(item)
