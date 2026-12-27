from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user, require_admin
from app.core.constants import Role
from app.models import User
from app.schemas.goods import GoodsCreate, GoodsUpdate, GoodsStatusUpdate, GoodsOut
from app.services import goods_service
from app.utils.response import success_response, page_response

router = APIRouter()


@router.get("", summary="商品列表（分页+名称/分类模糊查询）")
def list_goods(
    name: str | None = Query(None, description="商品名称模糊查询"),
    category: str | None = Query(None, description="商品分类模糊查询"),
    status: str | None = Query(None, description="状态筛选 on/off"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # 普通用户只能看到上架商品
    only_on_shelf = current_user.role != Role.ADMIN
    items, total = goods_service.list_goods(
        db, name=name, category=category, status=status,
        page=page, page_size=page_size, only_on_shelf=only_on_shelf,
    )
    return page_response([GoodsOut.model_validate(i).model_dump() for i in items], total, page, page_size)


@router.get("/{goods_id}", summary="商品详情")
def get_goods(
    goods_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    is_admin = current_user.role == Role.ADMIN
    goods = goods_service.get_goods_detail(db, goods_id, is_admin=is_admin)
    return success_response(GoodsOut.model_validate(goods).model_dump())


@router.post("", summary="新增商品（管理员）")
def create_goods(
    payload: GoodsCreate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    goods = goods_service.create_goods(db, payload, current_user.username)
    return success_response(GoodsOut.model_validate(goods).model_dump(), "商品新增成功")


@router.put("/{goods_id}", summary="编辑商品（管理员）")
def update_goods(
    goods_id: int,
    payload: GoodsUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    goods = goods_service.update_goods(db, goods_id, payload, current_user.username)
    return success_response(GoodsOut.model_validate(goods).model_dump(), "商品更新成功")


@router.delete("/{goods_id}", summary="删除商品（管理员，被引用则禁止）")
def delete_goods(
    goods_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    goods_service.delete_goods(db, goods_id, current_user.username)
    return success_response(None, "商品删除成功")


@router.patch("/{goods_id}/status", summary="商品上下架（管理员）")
def toggle_status(
    goods_id: int,
    payload: GoodsStatusUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    goods = goods_service.toggle_status(db, goods_id, payload.status, current_user.username)
    return success_response(GoodsOut.model_validate(goods).model_dump(), "商品状态更新成功")
