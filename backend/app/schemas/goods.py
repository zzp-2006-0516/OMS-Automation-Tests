from typing import Optional

from pydantic import BaseModel, Field


class GoodsCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="商品名称")
    category: str = Field(..., min_length=1, max_length=50, description="商品分类")
    image_url: Optional[str] = Field(None, description="图片地址")
    price: float = Field(..., description="单价（业务层校验不能为负）")
    stock: int = Field(..., description="库存数量（业务层校验不能为负）")
    description: Optional[str] = Field(None, description="商品描述")
    status: str = Field("on", description="上架状态：on=上架，off=下架")


class GoodsUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    image_url: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    description: Optional[str] = None
    status: Optional[str] = None


class GoodsStatusUpdate(BaseModel):
    status: str = Field(..., description="目标状态：on / off")


class GoodsOut(BaseModel):
    id: int
    name: str
    category: str
    image_url: Optional[str] = None
    price: float
    stock: int
    description: Optional[str] = None
    status: str

    class Config:
        from_attributes = True
