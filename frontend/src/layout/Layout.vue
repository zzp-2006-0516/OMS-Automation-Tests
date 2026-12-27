<template>
  <el-container class="layout-container" data-testid="main-layout">
    <el-aside width="220px" class="layout-aside">
      <div class="logo" data-testid="app-logo">商品订单管理系统</div>
      <el-menu
        :default-active="activeMenu"
        class="layout-menu"
        data-testid="side-menu"
        @select="handleMenuSelect"
      >
        <template v-for="item in menuList" :key="item.path">
          <el-menu-item :index="item.path" :data-testid="`menu-${item.key}`">
            <el-icon><component :is="item.icon" /></el-icon>
            <span>{{ item.title }}</span>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="layout-header">
        <div class="header-title" data-testid="page-title">{{ currentTitle }}</div>
        <div class="header-right">
          <el-tag :type="store.isAdmin ? 'danger' : 'success'" data-testid="user-role-tag">
            {{ store.isAdmin ? '管理员' : '普通用户' }}
          </el-tag>
          <span class="username" data-testid="current-username">{{ store.userInfo?.username }}</span>
          <el-button type="primary" link data-testid="logout-btn" @click="handleLogout">
            退出登录
          </el-button>
        </div>
      </el-header>
      <div class="tabs-bar" data-testid="tabs-bar">
        <div
          v-for="tab in tabsStore.tabs"
          :key="tab.path"
          class="nav-tab"
          :class="{ active: route.path === tab.path }"
          :data-testid="`nav-tab-${tabKey(tab.path)}`"
          @click="router.push(tab.path)"
        >
          <span class="tab-title">{{ tab.title }}</span>
          <el-icon
            v-if="tabsStore.tabs.length > 1"
            class="tab-close"
            :data-testid="`nav-tab-close-${tabKey(tab.path)}`"
            @click.stop="closeTab(tab.path)"
          ><Close /></el-icon>
        </div>
      </div>
      <el-main class="layout-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/store/user'
import { useTabsStore, tabKey } from '@/store/tabs'

const store = useUserStore()
const tabsStore = useTabsStore()
const route = useRoute()
const router = useRouter()

const allMenus = [
  { key: 'goods', path: '/goods', title: '商品列表', icon: 'Goods', roles: ['admin', 'user'] },
  { key: 'cart', path: '/cart', title: '购物车', icon: 'ShoppingCart', roles: ['admin', 'user'] },
  { key: 'my-orders', path: '/my-orders', title: '我的订单', icon: 'List', roles: ['admin', 'user'] },
  { key: 'admin-goods', path: '/admin/goods', title: '商品管理', icon: 'Box', roles: ['admin'] },
  { key: 'admin-orders', path: '/admin/orders', title: '全部订单', icon: 'Tickets', roles: ['admin'] },
  { key: 'admin-warehouses', path: '/admin/warehouses', title: '仓库管理', icon: 'House', roles: ['admin'] },
  { key: 'admin-inbound', path: '/admin/inbound', title: '入库管理', icon: 'BottomLeft', roles: ['admin'] },
  { key: 'admin-outbound', path: '/admin/outbound', title: '出库管理', icon: 'TopRight', roles: ['admin'] },
  { key: 'admin-inventory', path: '/admin/inventory', title: '库存管理', icon: 'Files', roles: ['admin'] },
  { key: 'admin-report', path: '/admin/report', title: '报表分析', icon: 'TrendCharts', roles: ['admin'] },
]

const menuList = computed(() => allMenus.filter((m) => m.roles.includes(store.role)))
const activeMenu = computed(() => route.path)
const currentTitle = computed(() => (route.meta.title as string) || '')

// 路由变化时自动加入标签页（带 title 的路由才记录）
watch(
  () => route.path,
  () => {
    const title = route.meta.title as string
    if (title) tabsStore.addTab(route.path, title)
  },
  { immediate: true },
)

function handleMenuSelect(index: string) {
  if (index && index !== route.path) {
    router.push(index)
  }
}

function closeTab(path: string) {
  const idx = tabsStore.tabs.findIndex((t) => t.path === path)
  tabsStore.removeTab(path)
  if (route.path === path) {
    const next = tabsStore.tabs[idx] || tabsStore.tabs[idx - 1] || tabsStore.tabs[0]
    router.push(next ? next.path : store.isAdmin ? '/admin/goods' : '/goods')
  }
}

async function handleLogout() {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '退出登录', {
      confirmButtonText: '确定退出',
      cancelButtonText: '取消',
      type: 'warning',
    })
  } catch {
    return // 用户取消，不退出
  }
  store.logout()
  tabsStore.clear()
  ElMessage.success('已退出登录')
  router.replace('/login')
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}
.layout-aside {
  background: #001529;
  color: #fff;
}
.logo {
  height: 60px;
  line-height: 60px;
  text-align: center;
  color: #fff;
  font-size: 16px;
  font-weight: bold;
  border-bottom: 1px solid #1f2d3d;
}
.layout-menu {
  border-right: none;
  background: #001529;
}
:deep(.el-menu-item) {
  color: #c9d1d9;
}
:deep(.el-menu-item.is-active) {
  background: #1890ff;
  color: #fff;
}
.layout-header {
  background: #fff;
  border-bottom: 1px solid #eee;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.header-title {
  font-size: 18px;
  font-weight: bold;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.tabs-bar {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 16px 0;
  background: #fff;
  border-bottom: 1px solid #eee;
  overflow-x: auto;
}
.nav-tab {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  font-size: 13px;
  color: #606266;
  background: #f5f7fa;
  border: 1px solid #e4e7ed;
  border-bottom: none;
  border-radius: 4px 4px 0 0;
  cursor: pointer;
  white-space: nowrap;
  user-select: none;
}
.nav-tab:hover {
  color: #409eff;
}
.nav-tab.active {
  color: #409eff;
  background: #fff;
  border-color: #409eff;
  font-weight: bold;
}
.tab-close {
  font-size: 12px;
  border-radius: 50%;
}
.tab-close:hover {
  color: #fff;
  background: #f56c6c;
}
.username {
  color: #333;
}
.layout-main {
  background: #f0f2f5;
  padding: 16px;
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
