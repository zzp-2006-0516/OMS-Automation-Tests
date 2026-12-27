<template>
  <div class="page" data-testid="my-orders-page">
    <el-card shadow="never">
      <div class="toolbar">
        <span>订单状态：</span>
        <el-select v-model="query.status" placeholder="全部" clearable style="width:160px" data-testid="my-orders-status-select" @change="handleSearch">
          <el-option v-for="(label, key) in ORDER_STATUS_LABEL" :key="key" :label="label" :value="key" />
        </el-select>
        <el-button type="primary" data-testid="my-orders-search-btn" @click="handleSearch">查询</el-button>
      </div>

      <el-table :data="list" v-loading="loading" border data-testid="my-orders-table">
        <el-table-column prop="order_no" label="订单号" min-width="200" data-testid="my-orders-col-no" />
        <el-table-column label="状态" width="110" data-testid="my-orders-col-status">
          <template #default="{ row }">
            <el-tag :type="ORDER_STATUS_TYPE[row.status]" :data-testid="`my-order-status-tag-${row.id}`">
              {{ ORDER_STATUS_LABEL[row.status] }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="总金额" width="120" data-testid="my-orders-col-amount">
          <template #default="{ row }">¥{{ row.total_amount.toFixed(2) }}</template>
        </el-table-column>
        <el-table-column label="下单时间" min-width="170" data-testid="my-orders-col-time">
          <template #default="{ row }">{{ row.created_at }}</template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right" data-testid="my-orders-col-actions">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :data-testid="`my-order-detail-btn-${row.id}`" @click="openDetail(row as Order)">详情</el-button>
            <el-button v-if="row.status === 'pending_paid'" size="small" type="success" link :data-testid="`my-order-pay-btn-${row.id}`" @click="handlePay(row as Order)">付款</el-button>
            <el-button v-if="row.status === 'pending_paid'" size="small" type="danger" link :data-testid="`my-order-cancel-btn-${row.id}`" @click="handleCancel(row as Order)">取消订单</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="query.page" v-model:page-size="query.page_size" :total="total"
          :page-sizes="[5,10,20]" layout="total, sizes, prev, pager, next" data-testid="my-orders-pagination"
          @size-change="fetchList" @current-change="fetchList"
        />
      </div>
    </el-card>

    <!-- 订单详情弹窗 -->
    <el-dialog v-model="detailVisible" title="订单详情" width="640px" data-testid="order-detail-dialog">
      <div v-if="detail" class="detail">
        <p>订单号：<span data-testid="detail-order-no">{{ detail.order_no }}</span></p>
        <p>状态：<el-tag :type="ORDER_STATUS_TYPE[detail.status]">{{ ORDER_STATUS_LABEL[detail.status] }}</el-tag></p>
        <p>总金额：<span class="amount">¥{{ detail.total_amount.toFixed(2) }}</span></p>
        <p>下单时间：{{ detail.created_at }}</p>
        <el-table :data="detail.items" border size="small" data-testid="detail-items-table">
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
import { listMyOrdersApi, getOrderApi, cancelOrderApi, payOrderApi } from '@/api'
import type { Order } from '@/types'
import { ORDER_STATUS_LABEL, ORDER_STATUS_TYPE } from '@/utils/constants'

const loading = ref(false)
const list = ref<Order[]>([])
const total = ref(0)
const query = reactive({ status: '', page: 1, page_size: 10 })

const detailVisible = ref(false)
const detail = ref<Order | null>(null)

async function fetchList() {
  loading.value = true
  try {
    const params: Record<string, any> = { page: query.page, page_size: query.page_size }
    if (query.status) params.status = query.status
    const data = await listMyOrdersApi(params)
    list.value = data.list
    total.value = data.total
  } catch {
    /* 请求失败已由拦截器提示 */
  } finally {
    loading.value = false
  }
}
function handleSearch() { query.page = 1; fetchList() }

async function openDetail(row: Order) {
  detail.value = await getOrderApi(row.id)
  detailVisible.value = true
}

async function handleCancel(row: Order) {
  try {
    await ElMessageBox.confirm(`确定取消订单【${row.order_no}】吗？取消后库存将归还。`, '取消订单', {
      confirmButtonText: '确定取消', cancelButtonText: '再想想', type: 'warning',
    })
  } catch { return }
  await cancelOrderApi(row.id)
  ElMessage.success('订单已取消，库存已归还')
  fetchList()
}

async function handlePay(row: Order) {
  await payOrderApi(row.id)
  ElMessage.success('支付成功')
  fetchList()
}

onMounted(fetchList)
</script>

<style scoped>
.toolbar { display: flex; align-items: center; gap: 10px; margin-bottom: 16px; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
.detail p { margin: 6px 0; }
.amount { color: #f56c6c; font-weight: bold; font-size: 16px; }
</style>
