"""系统常量：角色、商品状态、订单状态及其中文映射，便于测试断言。"""


class Role:
    ADMIN = "admin"
    USER = "user"


class GoodsStatus:
    ON = "on"    # 上架
    OFF = "off"  # 下架


class OrderStatus:
    PENDING_PAID = "pending_paid"  # 待付款
    PAID = "paid"                  # 已付款
    CANCELLED = "cancelled"        # 已取消
    COMPLETED = "completed"        # 已完成


GOODS_STATUS_LABELS = {
    GoodsStatus.ON: "上架",
    GoodsStatus.OFF: "下架",
}

ORDER_STATUS_LABELS = {
    OrderStatus.PENDING_PAID: "待付款",
    OrderStatus.PAID: "已付款",
    OrderStatus.CANCELLED: "已取消",
    OrderStatus.COMPLETED: "已完成",
}


# ============ 仓储管理 ============
class WarehouseStatus:
    ENABLED = "enabled"   # 启用
    DISABLED = "disabled"  # 停用


class InboundStatus:
    PENDING = "pending"    # 待入库
    CONFIRMED = "confirmed"  # 已入库


class OutboundStatus:
    PENDING = "pending"    # 待出库
    CONFIRMED = "confirmed"  # 已出库


WAREHOUSE_STATUS_LABELS = {
    WarehouseStatus.ENABLED: "启用",
    WarehouseStatus.DISABLED: "停用",
}

INBOUND_STATUS_LABELS = {
    InboundStatus.PENDING: "待入库",
    InboundStatus.CONFIRMED: "已入库",
}

OUTBOUND_STATUS_LABELS = {
    OutboundStatus.PENDING: "待出库",
    OutboundStatus.CONFIRMED: "已出库",
}
