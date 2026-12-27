from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CreateOrderRequest(BaseModel):
    cart_item_ids: list[int] = Field(..., description="勾选的购物车记录 id 列表")


class OrderItemOut(BaseModel):
    id: int
    order_id: int
    goods_id: int
    goods_name: str
    price: float
    quantity: int
    subtotal: float


class OrderOut(BaseModel):
    id: int
    order_no: str
    user_id: int
    username: Optional[str] = None
    total_amount: float
    status: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    items: list[OrderItemOut] = []
