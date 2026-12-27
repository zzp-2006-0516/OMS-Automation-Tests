"""仓储管理 Pydantic 校验模型。

字段约束在此声明，配合异常处理器返回中文友好提示，便于边界值/等价类测试断言。
"""
from typing import Optional

from pydantic import BaseModel, Field


# ---------- 仓库 ----------
class WarehouseCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=30, description="仓库编码")
    name: str = Field(..., min_length=1, max_length=100, description="仓库名称")
    location: Optional[str] = Field(None, max_length=200, description="所在位置")
    capacity: int = Field(0, ge=0, description="容量（>=0）")
    status: str = Field("enabled", description="状态：enabled/disabled")


class WarehouseUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    location: Optional[str] = Field(None, max_length=200)
    capacity: Optional[int] = Field(None, ge=0)
    status: Optional[str] = Field(None)


class WarehouseOut(BaseModel):
    id: int
    code: str
    name: str
    location: Optional[str] = None
    capacity: int
    status: str

    class Config:
        from_attributes = True


# ---------- 入库 ----------
class InboundCreate(BaseModel):
    goods_id: int = Field(..., ge=1, description="商品编号")
    warehouse_id: int = Field(..., ge=1, description="仓库编号")
    quantity: int = Field(..., ge=1, description="入库数量（>=1）")
    operator: str = Field("admin", min_length=1, max_length=50, description="经办人")
    remark: Optional[str] = Field(None, max_length=500, description="备注")


class InboundOut(BaseModel):
    id: int
    inbound_no: str
    goods_id: int
    goods_name: str
    warehouse_id: int
    warehouse_name: str
    quantity: int
    operator: str
    remark: Optional[str] = None
    status: str

    class Config:
        from_attributes = True


# ---------- 出库 ----------
class OutboundCreate(BaseModel):
    goods_id: int = Field(..., ge=1, description="商品编号")
    warehouse_id: int = Field(..., ge=1, description="仓库编号")
    quantity: int = Field(..., ge=1, description="出库数量（>=1）")
    operator: str = Field("admin", min_length=1, max_length=50, description="经办人")
    remark: Optional[str] = Field(None, max_length=500, description="备注")


class OutboundOut(BaseModel):
    id: int
    outbound_no: str
    goods_id: int
    goods_name: str
    warehouse_id: int
    warehouse_name: str
    quantity: int
    operator: str
    remark: Optional[str] = None
    status: str

    class Config:
        from_attributes = True


# ---------- 库存 ----------
class InventoryOut(BaseModel):
    id: int
    goods_id: int
    goods_name: str
    goods_category: str
    warehouse_id: int
    warehouse_name: str
    quantity: int
    warning_limit: int
    is_warning: bool

    class Config:
        from_attributes = True
