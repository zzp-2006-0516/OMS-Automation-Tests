from pydantic import BaseModel, Field

from app.schemas.goods import GoodsOut


class CartAddRequest(BaseModel):
    goods_id: int = Field(..., description="商品编号")
    quantity: int = Field(1, description="加入数量")


class CartUpdateQtyRequest(BaseModel):
    quantity: int = Field(..., description="新的购买数量")


class CartBatchDeleteRequest(BaseModel):
    ids: list[int] = Field(..., description="要删除的购物车记录 id 列表")


class CartSelectRequest(BaseModel):
    selected: bool = Field(..., description="是否勾选")


class CartItemOut(BaseModel):
    id: int
    user_id: int
    goods_id: int
    quantity: int
    selected: bool
    goods: GoodsOut
