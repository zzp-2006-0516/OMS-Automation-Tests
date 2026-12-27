import { http } from './request'
import type { LoginResult, UserInfo, PageData, Goods, CartItem, Order, Warehouse, InboundOrder, OutboundOrder, Inventory, ReportSummary } from '@/types'

// ---- 认证 ----
export function loginApi(username: string, password: string) {
  return http<LoginResult>({
    url: '/api/auth/login',
    method: 'post',
    data: { username, password },
    silent: true, // 登录页自行展示错误，避免全局弹窗与页面提示重复
  })
}
export function registerApi(username: string, password: string, confirm_password: string) {
  return http<LoginResult>({
    url: '/api/auth/register',
    method: 'post',
    data: { username, password, confirm_password },
    silent: true,
  })
}
export function getMeApi() {
  return http<UserInfo>({ url: '/api/auth/me', method: 'get' })
}

// ---- 商品 ----
export function listGoodsApi(params: Record<string, any>) {
  return http<PageData<Goods>>({ url: '/api/goods', method: 'get', params })
}
export function getGoodsApi(id: number) {
  return http<Goods>({ url: `/api/goods/${id}`, method: 'get' })
}
export function createGoodsApi(data: Partial<Goods>) {
  return http<Goods>({ url: '/api/goods', method: 'post', data })
}
export function updateGoodsApi(id: number, data: Partial<Goods>) {
  return http<Goods>({ url: `/api/goods/${id}`, method: 'put', data })
}
export function deleteGoodsApi(id: number) {
  return http<null>({ url: `/api/goods/${id}`, method: 'delete' })
}
export function toggleGoodsStatusApi(id: number, status: 'on' | 'off') {
  return http<Goods>({ url: `/api/goods/${id}/status`, method: 'patch', data: { status } })
}

// ---- 购物车 ----
export function listCartApi(params: Record<string, any>) {
  return http<PageData<CartItem>>({ url: '/api/cart', method: 'get', params })
}
export function addToCartApi(goods_id: number, quantity = 1) {
  return http<CartItem>({ url: '/api/cart', method: 'post', data: { goods_id, quantity } })
}
export function updateCartQtyApi(cartId: number, quantity: number) {
  return http<CartItem>({ url: `/api/cart/${cartId}/quantity`, method: 'put', data: { quantity } })
}
export function deleteCartItemApi(cartId: number) {
  return http<null>({ url: `/api/cart/${cartId}`, method: 'delete' })
}
export function batchDeleteCartApi(ids: number[]) {
  return http<{ deleted: number }>({ url: '/api/cart', method: 'delete', data: { ids } })
}
export function selectCartItemApi(cartId: number, selected: boolean) {
  return http<CartItem>({ url: `/api/cart/${cartId}/selected`, method: 'patch', data: { selected } })
}

// ---- 订单 ----
export function createOrderApi(cartItemIds: number[]) {
  return http<Order>({ url: '/api/orders', method: 'post', data: { cart_item_ids: cartItemIds } })
}
export function listMyOrdersApi(params: Record<string, any>) {
  return http<PageData<Order>>({ url: '/api/orders', method: 'get', params })
}
export function listAllOrdersApi(params: Record<string, any>) {
  return http<PageData<Order>>({ url: '/api/orders/all', method: 'get', params })
}
export function getOrderApi(id: number) {
  return http<Order>({ url: `/api/orders/${id}`, method: 'get' })
}
export function cancelOrderApi(id: number) {
  return http<Order>({ url: `/api/orders/${id}/cancel`, method: 'post' })
}
export function payOrderApi(id: number) {
  return http<Order>({ url: `/api/orders/${id}/pay`, method: 'post' })
}
export function completeOrderApi(id: number) {
  return http<Order>({ url: `/api/orders/${id}/complete`, method: 'patch' })
}

// ---- 仓储：仓库 ----
export function listWarehousesApi(params: Record<string, any>) {
  return http<PageData<Warehouse>>({ url: '/api/warehouse/warehouses', method: 'get', params })
}
export function allWarehousesApi() {
  return http<Warehouse[]>({ url: '/api/warehouse/warehouses/all', method: 'get' })
}
export function createWarehouseApi(data: Partial<Warehouse>) {
  return http<Warehouse>({ url: '/api/warehouse/warehouses', method: 'post', data })
}
export function updateWarehouseApi(id: number, data: Partial<Warehouse>) {
  return http<Warehouse>({ url: `/api/warehouse/warehouses/${id}`, method: 'put', data })
}
export function toggleWarehouseApi(id: number, status: string) {
  return http<Warehouse>({ url: `/api/warehouse/warehouses/${id}/status`, method: 'patch', params: { status } })
}
export function deleteWarehouseApi(id: number) {
  return http<null>({ url: `/api/warehouse/warehouses/${id}`, method: 'delete' })
}

// ---- 仓储：入库 ----
export function listInboundsApi(params: Record<string, any>) {
  return http<PageData<InboundOrder>>({ url: '/api/warehouse/inbounds', method: 'get', params })
}
export function createInboundApi(data: { goods_id: number; warehouse_id: number; quantity: number; operator?: string; remark?: string }) {
  return http<InboundOrder>({ url: '/api/warehouse/inbounds', method: 'post', data })
}
export function deleteInboundApi(id: number) {
  return http<null>({ url: `/api/warehouse/inbounds/${id}`, method: 'delete' })
}

// ---- 仓储：出库 ----
export function listOutboundsApi(params: Record<string, any>) {
  return http<PageData<OutboundOrder>>({ url: '/api/warehouse/outbounds', method: 'get', params })
}
export function createOutboundApi(data: { goods_id: number; warehouse_id: number; quantity: number; operator?: string; remark?: string }) {
  return http<OutboundOrder>({ url: '/api/warehouse/outbounds', method: 'post', data })
}
export function deleteOutboundApi(id: number) {
  return http<null>({ url: `/api/warehouse/outbounds/${id}`, method: 'delete' })
}

// ---- 仓储：库存与报表 ----
export function listInventoryApi(params: Record<string, any>) {
  return http<PageData<Inventory>>({ url: '/api/warehouse/inventory', method: 'get', params })
}
export function reportApi() {
  return http<ReportSummary>({ url: '/api/warehouse/report', method: 'get' })
}
