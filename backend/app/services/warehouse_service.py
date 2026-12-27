"""仓储业务逻辑：业务校验集中在 service 层，返回中文错误，便于异常场景测试断言。"""
import random
from datetime import datetime

from sqlalchemy.orm import Session

from app.dao import warehouse_dao as dao
from app.core.constants import WarehouseStatus, InboundStatus, OutboundStatus
from app.utils.exceptions import BizException, ErrorCode
from app.utils.log_util import write_operation_log


def _validate_status(status: str, allowed, field="状态") -> None:
    if status not in allowed:
        raise BizException(ErrorCode.BAD_REQUEST, f"{field}值不合法：{status}")


# ============ 仓库 ============
def get_warehouse_or_404(db: Session, wid: int):
    w = dao.get_warehouse_by_id(db, wid)
    if not w:
        raise BizException(ErrorCode.WAREHOUSE_NOT_FOUND, f"仓库不存在，编号：{wid}")
    return w


def list_warehouses(db, name=None, code=None, status=None, page=1, page_size=10):
    return dao.list_warehouses(db, name, code, status, page, page_size)


def create_warehouse(db, payload, username: str):
    if dao.get_warehouse_by_code(db, payload.code):
        raise BizException(ErrorCode.WAREHOUSE_CODE_EXISTS, f"仓库编码已存在：{payload.code}")
    _validate_status(payload.status, (WarehouseStatus.ENABLED, WarehouseStatus.DISABLED), "仓库状态")
    w = dao.create_warehouse(db, code=payload.code, name=payload.name,
                             location=payload.location, capacity=payload.capacity,
                             status=payload.status)
    write_operation_log(db, "create_warehouse", f"仓库:{w.name}({w.code})", username)
    return w


def update_warehouse(db, wid: int, payload, username: str):
    w = get_warehouse_or_404(db, wid)
    data = payload.model_dump(exclude_unset=True)
    if "status" in data:
        _validate_status(data["status"], (WarehouseStatus.ENABLED, WarehouseStatus.DISABLED), "仓库状态")
    w = dao.update_warehouse(db, w, data)
    write_operation_log(db, "update_warehouse", f"仓库:{w.name}(id={wid})", username)
    return w


def delete_warehouse(db, wid: int, username: str) -> None:
    w = get_warehouse_or_404(db, wid)
    rows, total = dao.list_inventory(db, warehouse_id=wid, page=1, page_size=1)
    if total > 0:
        raise BizException(ErrorCode.WAREHOUSE_HAS_STOCK, "该仓库仍有库存，禁止删除")
    name = w.name
    dao.delete_warehouse(db, w)
    write_operation_log(db, "delete_warehouse", f"仓库:{name}(id={wid})", username)


def toggle_warehouse(db, wid: int, status: str, username: str):
    w = get_warehouse_or_404(db, wid)
    _validate_status(status, (WarehouseStatus.ENABLED, WarehouseStatus.DISABLED), "仓库状态")
    w = dao.update_warehouse(db, w, {"status": status})
    label = "启用" if status == WarehouseStatus.ENABLED else "停用"
    write_operation_log(db, "toggle_warehouse", f"仓库:{w.name} {label}", username)
    return w


# ============ 入库 ============
def _make_inbound_no():
    return "IN" + datetime.now().strftime("%Y%m%d%H%M%S%f") + str(random.randint(100, 999))


def create_inbound(db, payload, username: str):
    goods = dao.get_goods_by_id(db, payload.goods_id)
    if not goods:
        raise BizException(ErrorCode.INBOUND_NOT_FOUND, f"商品不存在，编号：{payload.goods_id}")
    if payload.quantity < 1:
        raise BizException(ErrorCode.INBOUND_QTY_INVALID, "入库数量必须大于等于 1")
    w = get_warehouse_or_404(db, payload.warehouse_id)
    if w.status != WarehouseStatus.ENABLED:
        raise BizException(ErrorCode.WAREHOUSE_DISABLED, "仓库已停用，禁止入库")
    o = dao.create_inbound(
        db, inbound_no=_make_inbound_no(), goods_id=goods.id, goods_name=goods.name,
        warehouse_id=w.id, warehouse_name=w.name, quantity=payload.quantity,
        operator=payload.operator, remark=payload.remark, status=InboundStatus.CONFIRMED,
    )
    # 入库确认：库存台账增加
    inv = dao.ensure_inventory(db, goods.id, w.id)
    inv.quantity += payload.quantity
    db.commit()
    write_operation_log(db, "create_inbound", f"入库单:{o.inbound_no} {goods.name}x{payload.quantity}", username)
    return o


def list_inbounds(db, keyword=None, status=None, page=1, page_size=10):
    return dao.list_inbounds(db, keyword, status, page, page_size)


def delete_inbound(db, oid: int, username: str) -> None:
    o = dao.get_inbound_by_id(db, oid)
    if not o:
        raise BizException(ErrorCode.INBOUND_NOT_FOUND, f"入库单不存在，编号：{oid}")
    no = o.inbound_no
    dao.delete_inbound(db, o)
    write_operation_log(db, "delete_inbound", f"入库单:{no}", username)


# ============ 出库 ============
def _make_outbound_no():
    return "OUT" + datetime.now().strftime("%Y%m%d%H%M%S%f") + str(random.randint(100, 999))


def create_outbound(db, payload, username: str):
    goods = dao.get_goods_by_id(db, payload.goods_id)
    if not goods:
        raise BizException(ErrorCode.OUTBOUND_NOT_FOUND, f"商品不存在，编号：{payload.goods_id}")
    if payload.quantity < 1:
        raise BizException(ErrorCode.OUTBOUND_QTY_INVALID, "出库数量必须大于等于 1")
    w = get_warehouse_or_404(db, payload.warehouse_id)
    if w.status != WarehouseStatus.ENABLED:
        raise BizException(ErrorCode.WAREHOUSE_DISABLED, "仓库已停用，禁止出库")
    inv = dao.get_inventory(db, goods.id, w.id)
    current = inv.quantity if inv else 0
    if current < payload.quantity:
        raise BizException(
            ErrorCode.OUTBOUND_STOCK_INSUFFICIENT,
            f"库存不足：{goods.name} 在 {w.name} 现有 {current} 件，需出库 {payload.quantity} 件",
        )
    o = dao.create_outbound(
        db, outbound_no=_make_outbound_no(), goods_id=goods.id, goods_name=goods.name,
        warehouse_id=w.id, warehouse_name=w.name, quantity=payload.quantity,
        operator=payload.operator, remark=payload.remark, status=OutboundStatus.CONFIRMED,
    )
    inv.quantity -= payload.quantity  # 出库确认：库存台账减少
    db.commit()
    write_operation_log(db, "create_outbound", f"出库单:{o.outbound_no} {goods.name}x{payload.quantity}", username)
    return o


def list_outbounds(db, keyword=None, status=None, page=1, page_size=10):
    return dao.list_outbounds(db, keyword, status, page, page_size)


def delete_outbound(db, oid: int, username: str) -> None:
    o = dao.get_outbound_by_id(db, oid)
    if not o:
        raise BizException(ErrorCode.OUTBOUND_NOT_FOUND, f"出库单不存在，编号：{oid}")
    no = o.outbound_no
    dao.delete_outbound(db, o)
    write_operation_log(db, "delete_outbound", f"出库单:{no}", username)


# ============ 库存 ============
def list_inventory(db, goods_name=None, warehouse_id=None, warning_only=False, page=1, page_size=10):
    return dao.list_inventory(db, goods_name, warehouse_id, warning_only, page, page_size)


def report_summary(db):
    """报表分析：汇总入库/出库/库存关键指标。"""
    from sqlalchemy import func as sa_func
    from app.models import InboundOrder, OutboundOrder, Inventory, Warehouse, Goods
    total_inbound = db.query(sa_func.coalesce(sa_func.sum(InboundOrder.quantity), 0)).scalar()
    total_outbound = db.query(sa_func.coalesce(sa_func.sum(OutboundOrder.quantity), 0)).scalar()
    total_stock = db.query(sa_func.coalesce(sa_func.sum(Inventory.quantity), 0)).scalar()
    warning_count = db.query(Inventory).filter(Inventory.quantity < Inventory.warning_limit).count()
    warehouse_count = db.query(Warehouse).count()
    goods_count = db.query(Goods).count()
    # 各仓库库存分布
    dist = db.query(Warehouse.name, sa_func.coalesce(sa_func.sum(Inventory.quantity), 0)).outerjoin(
        Inventory, Warehouse.id == Inventory.warehouse_id).group_by(Warehouse.id).all()
    return {
        "total_inbound": int(total_inbound),
        "total_outbound": int(total_outbound),
        "total_stock": int(total_stock),
        "warning_count": warning_count,
        "warehouse_count": warehouse_count,
        "goods_count": goods_count,
        "warehouse_distribution": [{"name": n, "quantity": int(q)} for n, q in dist],
    }
