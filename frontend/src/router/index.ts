import { createRouter, createWebHistory, RouteRecordRaw } from 'vue-router'
import { useUserStore } from '@/store/user'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { public: true, title: '登录' },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { public: true, title: '注册' },
  },
  {
    path: '/',
    component: () => import('@/layout/Layout.vue'),
    redirect: '/goods',
    children: [
      {
        path: 'goods',
        name: 'GoodsList',
        component: () => import('@/views/GoodsList.vue'),
        meta: { title: '商品列表', icon: 'Goods', roles: ['admin', 'user'] },
      },
      {
        path: 'cart',
        name: 'Cart',
        component: () => import('@/views/Cart.vue'),
        meta: { title: '购物车', icon: 'ShoppingCart', roles: ['admin', 'user'] },
      },
      {
        path: 'my-orders',
        name: 'MyOrders',
        component: () => import('@/views/MyOrders.vue'),
        meta: { title: '我的订单', icon: 'List', roles: ['admin', 'user'] },
      },
      {
        path: 'admin/goods',
        name: 'GoodsManage',
        component: () => import('@/views/admin/GoodsManage.vue'),
        meta: { title: '商品管理', icon: 'Box', roles: ['admin'] },
      },
      {
        path: 'admin/orders',
        name: 'AllOrders',
        component: () => import('@/views/admin/AllOrders.vue'),
        meta: { title: '全部订单', icon: 'Tickets', roles: ['admin'] },
      },
      {
        path: 'admin/warehouses',
        name: 'WarehouseManage',
        component: () => import('@/views/admin/WarehouseManage.vue'),
        meta: { title: '仓库管理', icon: 'House', roles: ['admin'] },
      },
      {
        path: 'admin/inbound',
        name: 'InboundManage',
        component: () => import('@/views/admin/InboundManage.vue'),
        meta: { title: '入库管理', icon: 'BottomLeft', roles: ['admin'] },
      },
      {
        path: 'admin/outbound',
        name: 'OutboundManage',
        component: () => import('@/views/admin/OutboundManage.vue'),
        meta: { title: '出库管理', icon: 'TopRight', roles: ['admin'] },
      },
      {
        path: 'admin/inventory',
        name: 'InventoryManage',
        component: () => import('@/views/admin/InventoryManage.vue'),
        meta: { title: '库存管理', icon: 'Box', roles: ['admin'] },
      },
      {
        path: 'admin/report',
        name: 'ReportView',
        component: () => import('@/views/admin/ReportView.vue'),
        meta: { title: '报表分析', icon: 'TrendCharts', roles: ['admin'] },
      },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const store = useUserStore()
  if (to.meta.public) {
    if (store.isLoggedIn && (to.path === '/login' || to.path === '/register')) {
      return store.isAdmin ? '/admin/goods' : '/goods'
    }
    return true
  }
  if (!store.isLoggedIn) {
    return '/login'
  }
  const roles = to.meta.roles as string[] | undefined
  if (roles && !roles.includes(store.role)) {
    return store.isAdmin ? '/admin/goods' : '/goods'
  }
  return true
})

export default router
