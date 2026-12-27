from datetime import datetime

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, CheckConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.core.constants import OrderStatus


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False, comment="订单号")
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    total_amount: Mapped[float] = mapped_column(Float, nullable=False, default=0.0, comment="订单总金额")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=OrderStatus.PENDING_PAID, comment="订单状态")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    user: Mapped["User"] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = (
        CheckConstraint("quantity >= 1", name="ck_order_item_quantity_min"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    goods_id: Mapped[int] = mapped_column(Integer, ForeignKey("goods.id", ondelete="RESTRICT"), nullable=False, index=True)
    goods_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="商品名称快照")
    price: Mapped[float] = mapped_column(Float, nullable=False, comment="下单时单价快照")
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, comment="购买数量")
    subtotal: Mapped[float] = mapped_column(Float, nullable=False, comment="小计")

    order: Mapped["Order"] = relationship(back_populates="items")
