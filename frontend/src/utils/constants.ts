// 状态中文映射，便于前端展示与测试断言
export const GOODS_STATUS_LABEL: Record<string, string> = {
  on: '上架',
  off: '下架',
}

export const ORDER_STATUS_LABEL: Record<string, string> = {
  pending_paid: '待付款',
  paid: '已付款',
  cancelled: '已取消',
  completed: '已完成',
}

export type TagType = 'primary' | 'success' | 'warning' | 'info' | 'danger'

export const ORDER_STATUS_TYPE: Record<string, TagType> = {
  pending_paid: 'warning',
  paid: 'primary',
  cancelled: 'info',
  completed: 'success',
}

// ============ 仓储管理 ============
export const WAREHOUSE_STATUS_LABEL: Record<string, string> = {
  enabled: '启用',
  disabled: '停用',
}

export const INBOUND_STATUS_LABEL: Record<string, string> = {
  pending: '待入库',
  confirmed: '已入库',
}

export const OUTBOUND_STATUS_LABEL: Record<string, string> = {
  pending: '待出库',
  confirmed: '已出库',
}

export const INBOUND_STATUS_TYPE: Record<string, TagType> = {
  pending: 'warning',
  confirmed: 'success',
}

export const OUTBOUND_STATUS_TYPE: Record<string, TagType> = {
  pending: 'warning',
  confirmed: 'success',
}
