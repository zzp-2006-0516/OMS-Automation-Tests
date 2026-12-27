from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user, require_admin
from app.core.constants import Role
from app.models import User
from app.schemas.order import CreateOrderRequest
from app.services import order_service
from app.utils.response import success_response, page_response

router = APIRouter()


@router.post("", summary="从购物车勾选商品生成订单")
def create_order(
    payload: CreateOrderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = order_service.create_order(db, current_user.id, payload.cart_item_ids, current_user.username)
    return success_response(order, "订单生成成功")


@router.get("", summary="当前用户的订单列表（分页，可按状态筛选）")
def list_my_orders(
    status: str | None = Query(None, description="订单状态筛选"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items, total = order_service.list_user_orders(db, current_user.id, status, page, page_size)
    return page_response(items, total, page, page_size)


@router.get("/all", summary="全部用户订单（管理员，多条件筛选分页）")
def list_all_orders(
    order_no: str | None = Query(None, description="订单号模糊查询"),
    status: str | None = Query(None, description="订单状态筛选"),
    username: str | None = Query(None, description="下单用户名模糊查询"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    items, total = order_service.list_all_orders(db, order_no, status, username, page, page_size)
    return page_response(items, total, page, page_size)


@router.get("/{order_id}", summary="订单详情")
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    is_admin = current_user.role == Role.ADMIN
    order = order_service.get_order_detail(db, order_id, current_user.id, is_admin)
    return success_response(order)


@router.post("/{order_id}/cancel", summary="取消待付款订单（归还库存）")
def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    is_admin = current_user.role == Role.ADMIN
    order = order_service.cancel_order(db, order_id, current_user.id, is_admin, current_user.username)
    return success_response(order, "订单已取消，库存已归还")


@router.post("/{order_id}/pay", summary="模拟支付：待付款 -> 已付款")
def pay_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    is_admin = current_user.role == Role.ADMIN
    order = order_service.pay_order(db, order_id, current_user.id, is_admin, current_user.username)
    return success_response(order, "支付成功")


@router.patch("/{order_id}/complete", summary="标记订单为已完成（管理员）")
def complete_order(
    order_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    order = order_service.mark_completed(db, order_id, current_user.username)
    return success_response(order, "订单已标记为已完成")
