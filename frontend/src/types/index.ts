// 全局类型定义
export interface UserInfo {
  id: number
  username: string
  role: 'admin' | 'user'
}

export interface LoginResult {
  access_token: string
  token_type: string
  user: UserInfo
}

export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
}

export interface PageData<T> {
  list: T[]
  total: number
  page: number
  page_size: number
}

export interface Goods {
  id: number
  name: string
  category: string
  image_url?: string | null
  price: number
  stock: number
  description?: string | null
  status: 'on' | 'off'
}

export interface CartItem {
  id: number
  user_id: number
  goods_id: number
  quantity: number
  selected: boolean
  goods: Goods
}

export interface OrderItem {
  id: number
  order_id: number
  goods_id: number
  goods_name: string
  price: number
  quantity: number
  subtotal: number
}

export interface Order {
  id: number
  order_no: string
  user_id: number
  username?: string | null
  total_amount: number
  status: OrderStatus
  created_at?: string | null
  updated_at?: string | null
  items?: OrderItem[]
}

export type OrderStatus = 'pending_paid' | 'paid' | 'cancelled' | 'completed'

// ============ 仓储管理 ============
export interface Warehouse {
  id: number
  code: string
  name: string
  location?: string | null
  capacity: number
  status: 'enabled' | 'disabled'
}

export interface InboundOrder {
  id: number
  inbound_no: string
  goods_id: number
  goods_name: string
  warehouse_id: number
  warehouse_name: string
  quantity: number
  operator: string
  remark?: string | null
  status: 'pending' | 'confirmed'
}

export interface OutboundOrder {
  id: number
  outbound_no: string
  goods_id: number
  goods_name: string
  warehouse_id: number
  warehouse_name: string
  quantity: number
  operator: string
  remark?: string | null
  status: 'pending' | 'confirmed'
}

export interface Inventory {
  id: number
  goods_id: number
  goods_name: string
  goods_category: string
  warehouse_id: number
  warehouse_name: string
  quantity: number
  warning_limit: number
  is_warning: boolean
}

export interface ReportSummary {
  total_inbound: number
  total_outbound: number
  total_stock: number
  warning_count: number
  warehouse_count: number
  goods_count: number
  warehouse_distribution: { name: string; quantity: number }[]
}
