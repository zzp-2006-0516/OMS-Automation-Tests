"""仓储管理接口：仓库、入库、出库、库存、报表。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, require_admin, get_current_user
from app.models import User
from app.schemas.warehouse import (
    WarehouseCreate, WarehouseUpdate, WarehouseOut,
    InboundCreate, InboundOut,
    OutboundCreate, OutboundOut,
    InventoryOut,
)
from app.services import warehouse_service as svc
from app.utils.response import success_response, page_response

router = APIRouter()


# ============ 仓库 ============
@router.get("/warehouses", summary="仓库列表（分页+筛选）")
def list_warehouses(
    name: str | None = Query(None), code: str | None = Query(None), status: str | None = Query(None),
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    items, total = svc.list_warehouses(db, name, code, status, page, page_size)
    return page_response([WarehouseOut.model_validate(i).model_dump() for i in items], total, page, page_size)


@router.get("/warehouses/all", summary="全部启用仓库（下拉框用）")
def all_warehouses(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    from app.dao import warehouse_dao as dao
    items = dao.all_warehouses(db, only_enabled=True)
    return success_response([WarehouseOut.model_validate(i).model_dump() for i in items])


@router.post("/warehouses", summary="新增仓库（管理员）")
def create_warehouse(payload: WarehouseCreate, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    w = svc.create_warehouse(db, payload, current_user.username)
    return success_response(WarehouseOut.model_validate(w).model_dump(), "仓库新增成功")


@router.put("/warehouses/{wid}", summary="编辑仓库（管理员）")
def update_warehouse(wid: int, payload: WarehouseUpdate, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    w = svc.update_warehouse(db, wid, payload, current_user.username)
    return success_response(WarehouseOut.model_validate(w).model_dump(), "仓库更新成功")


@router.patch("/warehouses/{wid}/status", summary="启用/停用仓库（管理员）")
def toggle_warehouse(wid: int, status: str = Query(..., description="enabled/disabled"),
                     current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    w = svc.toggle_warehouse(db, wid, status, current_user.username)
    return success_response(WarehouseOut.model_validate(w).model_dump(), "仓库状态更新成功")


@router.delete("/warehouses/{wid}", summary="删除仓库（管理员，有库存禁止）")
def delete_warehouse(wid: int, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    svc.delete_warehouse(db, wid, current_user.username)
    return success_response(None, "仓库删除成功")


# ============ 入库 ============
@router.get("/inbounds", summary="入库单列表（分页+筛选）")
def list_inbounds(
    keyword: str | None = Query(None), status: str | None = Query(None),
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    items, total = svc.list_inbounds(db, keyword, status, page, page_size)
    return page_response([InboundOut.model_validate(i).model_dump() for i in items], total, page, page_size)


@router.post("/inbounds", summary="新增入库单（管理员，确认后增加库存）")
def create_inbound(payload: InboundCreate, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    o = svc.create_inbound(db, payload, current_user.username)
    return success_response(InboundOut.model_validate(o).model_dump(), "入库成功，库存已增加")


@router.delete("/inbounds/{oid}", summary="删除入库单（管理员）")
def delete_inbound(oid: int, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    svc.delete_inbound(db, oid, current_user.username)
    return success_response(None, "入库单删除成功")


# ============ 出库 ============
@router.get("/outbounds", summary="出库单列表（分页+筛选）")
def list_outbounds(
    keyword: str | None = Query(None), status: str | None = Query(None),
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    items, total = svc.list_outbounds(db, keyword, status, page, page_size)
    return page_response([OutboundOut.model_validate(i).model_dump() for i in items], total, page, page_size)


@router.post("/outbounds", summary="新增出库单（管理员，校验库存并减少）")
def create_outbound(payload: OutboundCreate, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    o = svc.create_outbound(db, payload, current_user.username)
    return success_response(OutboundOut.model_validate(o).model_dump(), "出库成功，库存已减少")


@router.delete("/outbounds/{oid}", summary="删除出库单（管理员）")
def delete_outbound(oid: int, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    svc.delete_outbound(db, oid, current_user.username)
    return success_response(None, "出库单删除成功")


# ============ 库存 ============
def _inventory_out(row):
    inv, goods, warehouse = row
    return InventoryOut(
        id=inv.id, goods_id=goods.id, goods_name=goods.name, goods_category=goods.category,
        warehouse_id=warehouse.id, warehouse_name=warehouse.name, quantity=inv.quantity,
        warning_limit=inv.warning_limit, is_warning=inv.quantity < inv.warning_limit,
    ).model_dump()


@router.get("/inventory", summary="库存台账（分页+筛选+预警）")
def list_inventory(
    goods_name: str | None = Query(None), warehouse_id: int | None = Query(None),
    warning_only: bool = Query(False),
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    rows, total = svc.list_inventory(db, goods_name, warehouse_id, warning_only, page, page_size)
    return page_response([_inventory_out(r) for r in rows], total, page, page_size)


@router.get("/report", summary="报表分析汇总")
def report(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return success_response(svc.report_summary(db))
