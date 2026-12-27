from datetime import datetime

from sqlalchemy import String, Integer, Float, Text, DateTime, CheckConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.core.constants import GoodsStatus


class Goods(Base):
    __tablename__ = "goods"
    __table_args__ = (
        CheckConstraint("stock >= 0", name="ck_goods_stock_non_negative"),
        CheckConstraint("price >= 0", name="ck_goods_price_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, comment="商品编号")
    name: Mapped[str] = mapped_column(String(100), index=True, nullable=False, comment="商品名称")
    category: Mapped[str] = mapped_column(String(50), index=True, nullable=False, comment="商品分类")
    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True, comment="图片地址")
    price: Mapped[float] = mapped_column(Float, nullable=False, default=0.0, comment="单价")
    stock: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="库存数量")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="商品描述")
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=GoodsStatus.ON, comment="上架状态 on/off")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    cart_items: Mapped[list["CartItem"]] = relationship(back_populates="goods")
