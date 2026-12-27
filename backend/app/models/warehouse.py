"""仓储管理模型：仓库(仓位)、入库单、出库单、库存台账。"""
from datetime import datetime

from sqlalchemy import String, Integer, Float, Text, DateTime, ForeignKey, CheckConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.core.constants import WarehouseStatus, InboundStatus, OutboundStatus


class Warehouse(Base):
    """仓库/仓位基础信息。"""
    __tablename__ = "warehouses"
    __table_args__ = (
        CheckConstraint("capacity >= 0", name="ck_warehouse_capacity_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True, nullable=False, comment="仓库编码")
    name: Mapped[str] = mapped_column(String(100), index=True, nullable=False, comment="仓库名称")
    location: Mapped[str | None] = mapped_column(String(200), nullable=True, comment="所在位置")
    capacity: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="容量")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=WarehouseStatus.ENABLED, comment="状态")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)

    inventories: Mapped[list["Inventory"]] = relationship(back_populates="warehouse")


class InboundOrder(Base):
    """入库单：记录一次商品入库业务。"""
    __tablename__ = "inbound_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    inbound_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False, comment="入库单号 IN...")
    goods_id: Mapped[int] = mapped_column(Integer, ForeignKey("goods.id", ondelete="RESTRICT"), nullable=False, index=True)
    goods_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="商品名称快照")
    warehouse_id: Mapped[int] = mapped_column(Integer, ForeignKey("warehouses.id", ondelete="RESTRICT"), nullable=False, index=True)
    warehouse_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="仓库名称快照")
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, comment="入库数量")
    operator: Mapped[str] = mapped_column(String(50), nullable=False, default="admin", comment="经办人")
    remark: Mapped[str | None] = mapped_column(Text, nullable=True, comment="备注")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=InboundStatus.PENDING, comment="状态")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)


class OutboundOrder(Base):
    """出库单：记录一次商品出库业务。"""
    __tablename__ = "outbound_orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    outbound_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False, comment="出库单号 OUT...")
    goods_id: Mapped[int] = mapped_column(Integer, ForeignKey("goods.id", ondelete="RESTRICT"), nullable=False, index=True)
    goods_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="商品名称快照")
    warehouse_id: Mapped[int] = mapped_column(Integer, ForeignKey("warehouses.id", ondelete="RESTRICT"), nullable=False, index=True)
    warehouse_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="仓库名称快照")
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, comment="出库数量")
    operator: Mapped[str] = mapped_column(String(50), nullable=False, default="admin", comment="经办人")
    remark: Mapped[str | None] = mapped_column(Text, nullable=True, comment="备注")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=OutboundStatus.PENDING, comment="状态")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)


class Inventory(Base):
    """库存台账：某商品在某仓库的实时库存（唯一约束 goods_id + warehouse_id）。"""
    __tablename__ = "inventory"
    __table_args__ = (
        CheckConstraint("quantity >= 0", name="ck_inventory_quantity_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    goods_id: Mapped[int] = mapped_column(Integer, ForeignKey("goods.id", ondelete="CASCADE"), nullable=False, index=True)
    warehouse_id: Mapped[int] = mapped_column(Integer, ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False, index=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="库存数量")
    warning_limit: Mapped[int] = mapped_column(Integer, nullable=False, default=10, comment="库存预警阈值")
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    warehouse: Mapped["Warehouse"] = relationship(back_populates="inventories")
