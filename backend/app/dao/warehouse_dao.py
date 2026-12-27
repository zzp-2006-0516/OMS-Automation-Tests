"""仓储数据访问层：仓库、入库单、出库单、库存台账。"""
from sqlalchemy.orm import Session

from app.models import Warehouse, InboundOrder, OutboundOrder, Inventory, Goods


# ---------- 仓库 ----------
def get_warehouse_by_id(db: Session, wid: int) -> Warehouse | None:
    return db.query(Warehouse).filter(Warehouse.id == wid).first()


def get_warehouse_by_code(db: Session, code: str) -> Warehouse | None:
    return db.query(Warehouse).filter(Warehouse.code == code).first()


def list_warehouses(db: Session, name=None, code=None, status=None, page=1, page_size=10):
    q = db.query(Warehouse)
    if name:
        q = q.filter(Warehouse.name.like(f"%{name}%"))
    if code:
        q = q.filter(Warehouse.code.like(f"%{code}%"))
    if status:
        q = q.filter(Warehouse.status == status)
    total = q.count()
    items = q.order_by(Warehouse.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def all_warehouses(db: Session, only_enabled=False):
    q = db.query(Warehouse)
    if only_enabled:
        q = q.filter(Warehouse.status == "enabled")
    return q.order_by(Warehouse.id.asc()).all()


def create_warehouse(db: Session, **kwargs) -> Warehouse:
    w = Warehouse(**kwargs)
    db.add(w)
    db.commit()
    db.refresh(w)
    return w


def update_warehouse(db: Session, w: Warehouse, data: dict) -> Warehouse:
    for k, v in data.items():
        if v is not None:
            setattr(w, k, v)
    db.commit()
    db.refresh(w)
    return w


def delete_warehouse(db: Session, w: Warehouse) -> None:
    db.delete(w)
    db.commit()


# ---------- 入库单 ----------
def create_inbound(db: Session, **kwargs) -> InboundOrder:
    o = InboundOrder(**kwargs)
    db.add(o)
    db.commit()
    db.refresh(o)
    return o


def get_inbound_by_id(db: Session, oid: int) -> InboundOrder | None:
    return db.query(InboundOrder).filter(InboundOrder.id == oid).first()


def list_inbounds(db: Session, keyword=None, status=None, page=1, page_size=10):
    q = db.query(InboundOrder)
    if keyword:
        q = q.filter(
            (InboundOrder.inbound_no.like(f"%{keyword}%")) |
            (InboundOrder.goods_name.like(f"%{keyword}%"))
        )
    if status:
        q = q.filter(InboundOrder.status == status)
    total = q.count()
    items = q.order_by(InboundOrder.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def delete_inbound(db: Session, o: InboundOrder) -> None:
    db.delete(o)
    db.commit()


# ---------- 出库单 ----------
def create_outbound(db: Session, **kwargs) -> OutboundOrder:
    o = OutboundOrder(**kwargs)
    db.add(o)
    db.commit()
    db.refresh(o)
    return o


def get_outbound_by_id(db: Session, oid: int) -> OutboundOrder | None:
    return db.query(OutboundOrder).filter(OutboundOrder.id == oid).first()


def list_outbounds(db: Session, keyword=None, status=None, page=1, page_size=10):
    q = db.query(OutboundOrder)
    if keyword:
        q = q.filter(
            (OutboundOrder.outbound_no.like(f"%{keyword}%")) |
            (OutboundOrder.goods_name.like(f"%{keyword}%"))
        )
    if status:
        q = q.filter(OutboundOrder.status == status)
    total = q.count()
    items = q.order_by(OutboundOrder.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def delete_outbound(db: Session, o: OutboundOrder) -> None:
    db.delete(o)
    db.commit()


# ---------- 库存台账 ----------
def get_inventory(db: Session, goods_id: int, warehouse_id: int) -> Inventory | None:
    return db.query(Inventory).filter(
        Inventory.goods_id == goods_id, Inventory.warehouse_id == warehouse_id
    ).first()


def ensure_inventory(db: Session, goods_id: int, warehouse_id: int, warning_limit=10) -> Inventory:
    inv = get_inventory(db, goods_id, warehouse_id)
    if not inv:
        inv = Inventory(goods_id=goods_id, warehouse_id=warehouse_id,
                        quantity=0, warning_limit=warning_limit)
        db.add(inv)
        db.flush()
    return inv


def list_inventory(db: Session, goods_name=None, warehouse_id=None, warning_only=False,
                   page=1, page_size=10):
    q = db.query(Inventory, Goods, Warehouse).join(Goods, Inventory.goods_id == Goods.id).join(
        Warehouse, Inventory.warehouse_id == Warehouse.id)
    if goods_name:
        q = q.filter(Goods.name.like(f"%{goods_name}%"))
    if warehouse_id:
        q = q.filter(Inventory.warehouse_id == warehouse_id)
    if warning_only:
        q = q.filter(Inventory.quantity < Inventory.warning_limit)
    total = q.count()
    rows = q.order_by(Inventory.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return rows, total


def get_goods_by_id(db: Session, goods_id: int) -> Goods | None:
    return db.query(Goods).filter(Goods.id == goods_id).first()
