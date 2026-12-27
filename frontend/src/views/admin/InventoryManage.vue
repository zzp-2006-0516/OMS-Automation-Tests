<template>
  <div class="page" data-testid="inventory-manage-page">
    <el-card shadow="never">
      <div class="toolbar">
        <el-input v-model="query.goods_name" placeholder="商品名称" clearable style="width: 180px"
          data-testid="inventory-goods-search-input" @keyup.enter="handleSearch" />
        <el-select v-model="query.warehouse_id" placeholder="仓库" clearable style="width: 160px"
          data-testid="inventory-warehouse-search-select">
          <el-option v-for="w in warehouseOptions" :key="w.id" :label="w.name" :value="w.id" />
        </el-select>
        <el-checkbox v-model="query.warning_only" data-testid="inventory-warning-checkbox">仅看预警</el-checkbox>
        <el-button type="primary" data-testid="inventory-search-btn" @click="handleSearch">查询</el-button>
        <el-button data-testid="inventory-reset-btn" @click="handleReset">重置</el-button>
      </div>

      <el-table :data="list" v-loading="loading" border data-testid="inventory-table" stripe>
        <el-table-column prop="id" label="编号" width="70" data-testid="inventory-col-id" />
        <el-table-column prop="goods_name" label="商品名称" min-width="150" data-testid="inventory-col-goods" />
        <el-table-column prop="goods_category" label="分类" width="120" data-testid="inventory-col-category" />
        <el-table-column prop="warehouse_name" label="仓库" min-width="130" data-testid="inventory-col-warehouse" />
        <el-table-column prop="quantity" label="库存数量" width="110" data-testid="inventory-col-qty">
          <template #default="{ row }">
            <span :class="{ 'stock-warning': row.is_warning }" :data-testid="`inventory-qty-${row.id}`">{{ row.quantity }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="warning_limit" label="预警阈值" width="100" data-testid="inventory-col-warning-limit" />
        <el-table-column label="状态" width="100" data-testid="inventory-col-status">
          <template #default="{ row }">
            <el-tag :type="row.is_warning ? 'danger' : 'success'" :data-testid="`inventory-status-tag-${row.id}`">
              {{ row.is_warning ? '库存预警' : '正常' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="query.page" v-model:page-size="query.page_size"
          :total="total" :page-sizes="[5, 10, 20, 50]" layout="total, sizes, prev, pager, next, jumper"
          data-testid="inventory-pagination" @size-change="fetchList" @current-change="fetchList" />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { listInventoryApi, allWarehousesApi } from '@/api'
import type { Inventory, Warehouse } from '@/types'

const loading = ref(false)
const list = ref<Inventory[]>([])
const total = ref(0)
const warehouseOptions = ref<Warehouse[]>([])
const query = reactive({ goods_name: '', warehouse_id: null as number | null, warning_only: false, page: 1, page_size: 10 })

async function fetchList() {
  loading.value = true
  try {
    const params: Record<string, any> = { ...query }
    if (!params.warehouse_id) delete params.warehouse_id
    const data = await listInventoryApi(params)
    list.value = data.list
    total.value = data.total
  } catch { /* 拦截器已提示 */ } finally { loading.value = false }
}
function handleSearch() { query.page = 1; fetchList() }
function handleReset() {
  query.goods_name = ''; query.warehouse_id = null; query.warning_only = false; query.page = 1; fetchList()
}
async function loadWarehouses() {
  try { warehouseOptions.value = await allWarehousesApi() } catch { /* 已提示 */ }
}

onMounted(() => { fetchList(); loadWarehouses() })
</script>

<style scoped>
.page { height: 100%; }
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; flex-wrap: wrap; align-items: center; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
.stock-warning { color: #f56c6c; font-weight: bold; }
</style>
