<template>
  <div class="page" data-testid="all-orders-page">
    <el-card shadow="never">
      <div class="toolbar">
        <el-input v-model="query.order_no" placeholder="订单号" clearable style="width:180px" data-testid="all-orders-no-input" @keyup.enter="handleSearch" />
        <el-input v-model="query.username" placeholder="下单用户" clearable style="width:160px" data-testid="all-orders-user-input" @keyup.enter="handleSearch" />
        <el-select v-model="query.status" placeholder="订单状态" clearable style="width:150px" data-testid="all-orders-status-select">
          <el-option v-for="(label, key) in ORDER_STATUS_LABEL" :key="key" :label="label" :value="key" />
        </el-select>
        <el-button type="primary" data-testid="all-orders-search-btn" @click="handleSearch">查询</el-button>
        <el-button data-testid="all-orders-reset-btn" @click="handleReset">重置</el-button>
      </div>

      <el-table :data="list" v-loading="loading" border data-testid="all-orders-table">
        <el-table-column prop="order_no" label="订单号" min-width="200" data-testid="all-orders-col-no" />
        <el-table-column prop="username" label="下单用户" width="120" data-testid="all-orders-col-user" />
        <el-table-column label="状态" width="110" data-testid="all-orders-col-status">
          <template #default="{ row }">
            <el-tag :type="ORDER_STATUS_TYPE[row.status]" :data-testid="`all-order-status-tag-${row.id}`">
              {{ ORDER_STATUS_LABEL[row.status] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="总金额" width="120" data-testid="all-orders-col-amount">
          <template #default="{ row }">¥{{ row.total_amount.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column label="下单时间" min-width="170" data-testid="all-orders-col-time">
          <template #default="{ row }">{{ row.created_at }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right" data-testid="all-orders-col-actions">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :data-testid="`all-order-detail-btn-${row.id}`" @click="openDetail(row as Order)">详情</el-button>
            <el-button
              v-if="row.status === 'paid'"
              size="small" type="success" link
              :data-testid="`all-order-complete-btn-${row.id}`"
              @click="handleComplete(row as Order)"
            >标记完成</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="query.page" v-model:page-size="query.page_size" :total="total"
          :page-sizes="[5,10,20,50]" layout="total, sizes, prev, pager, next, jumper" data-testid="all-orders-pagination"
          @size-change="fetchList" @current-change="fetchList"
        />
      </div>
    </el-card>

    <el-dialog v-model="detailVisible" title="订单详情" width="640px" data-testid="all-order-detail-dialog">
      <div v-if="detail" class="detail">
        <p>订单号：<span data-testid="all-detail-order-no">{{ detail.order_no }}</span></p>
        <p>下单用户：{{ detail.username }}</p>
        <p>状态：<el-tag :type="ORDER_STATUS_TYPE[detail.status]">{{ ORDER_STATUS_LABEL[detail.status] }}</el-tag></p>
        <p>总金额：<span class="amount">¥{{ detail.total_amount.toFixed(2) }}</span></p>
        <p>下单时间：{{ detail.created_at }}</p>
        <el-table :data="detail.items" border size="small" data-testid="all-detail-items-table">
          <el-table-column prop="goods_name" label="商品" />
          <el-table-column prop="price" label="单价" />
          <el-table-column prop="quantity" label="数量" />
          <el-table-column prop="subtotal" label="小计" />
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { listAllOrdersApi, getOrderApi, completeOrderApi } from '@/api'
import type { Order } from '@/types'
import { ORDER_STATUS_LABEL, ORDER_STATUS_TYPE } from '@/utils/constants'

const loading = ref(false)
const list = ref<Order[]>([])
const total = ref(0)
const query = reactive({ order_no: '', username: '', status: '', page: 1, page_size: 10 })

const detailVisible = ref(false)
const detail = ref<Order | null>(null)

async function fetchList() {
  loading.value = true
  try {
    const data = await listAllOrdersApi({ ...query })
    list.value = data.list
    total.value = data.total
  } catch {
    /* 请求失败已由拦截器提示 */
  } finally {
    loading.value = false
  }
}
function handleSearch() { query.page = 1; fetchList() }
function handleReset() { query.order_no = ''; query.username = ''; query.status = ''; query.page = 1; fetchList() }

async function openDetail(row: Order) {
  detail.value = await getOrderApi(row.id)
  detailVisible.value = true
}

async function handleComplete(row: Order) {
  try {
    await ElMessageBox.confirm(`确定将订单【${row.order_no}】标记为已完成吗？`, '标记完成', {
      confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning',
    })
  } catch { return }
  await completeOrderApi(row.id)
  ElMessage.success('订单已标记为已完成')
  fetchList()
}

onMounted(fetchList)
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; flex-wrap: wrap; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
.detail p { margin: 6px 0; }
.amount { color: #f56c6c; font-weight: bold; font-size: 16px; }
</style>
