<template>
  <div class="page" data-testid="cart-page">
    <el-card shadow="never">
      <div class="toolbar">
        <el-button type="danger" data-testid="cart-batch-delete-btn" @click="handleBatchDelete">批量删除</el-button>
        <div class="selected-info">
          已选 <span data-testid="cart-selected-count">{{ selectedIds.length }}</span> 件，
          合计：<span class="total" data-testid="cart-selected-total">¥{{ selectedTotal.toFixed(2) }}</span>
        </div>
        <el-button
          type="primary"
          data-testid="cart-submit-order-btn"
          :disabled="selectedIds.length === 0"
          @click="handleCreateOrder"
        >生成订单</el-button>
      </div>

      <el-table
        :data="list"
        v-loading="loading"
        border
        data-testid="cart-table"
        @selection-change="handleSelectionChange"
        ref="tableRef"
      >
        <el-table-column type="selection" width="55" data-testid="cart-col-select" />
        <el-table-column label="商品" min-width="260" data-testid="cart-col-goods">
          <template #default="{ row }">
            <div class="goods-cell">
              <el-image :src="row.goods.image_url || ''" style="width:60px;height:60px" fit="cover">
                <template #error><div class="img-placeholder">无图</div></template>
              </el-image>
              <div class="goods-info">
                <div class="goods-name" :data-testid="`cart-goods-name-${row.id}`">{{ row.goods.name }}</div>
                <div class="goods-cat">分类：{{ row.goods.category }}</div>
                <el-tag v-if="row.goods.status !== 'on'" type="info" size="small" data-testid="cart-goods-off-tag">已下架</el-tag>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="单价" width="120" data-testid="cart-col-price">
          <template #default="{ row }">¥{{ row.goods.price }}</template>
        </el-table-column>
        <el-table-column label="库存" width="90" data-testid="cart-col-stock">
          <template #default="{ row }">{{ row.goods.stock }}</template>
        </el-table-column>
        <el-table-column label="数量" width="180" data-testid="cart-col-qty">
          <template #default="{ row }">
            <el-input-number
              v-model="row.quantity"
              :min="1"
              :max="row.goods.stock"
              size="small"
              :data-testid="`cart-qty-input-${row.id}`"
              @change="(v) => handleQtyChange(row as CartItem, v as number)"
            />
          </template>
        </el-table-column>
        <el-table-column label="小计" width="120" data-testid="cart-col-subtotal">
          <template #default="{ row }">¥{{ (row.goods.price * row.quantity).toFixed(2) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right" data-testid="cart-col-actions">
          <template #default="{ row }">
            <el-button size="small" type="danger" link :data-testid="`cart-delete-btn-${row.id}`" @click="handleDelete(row as CartItem)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="query.page"
          v-model:page-size="query.page_size"
          :total="total"
          :page-sizes="[5, 10, 20]"
          layout="total, sizes, prev, pager, next"
          data-testid="cart-pagination"
          @size-change="fetchList"
          @current-change="fetchList"
        />
      </div>

      <el-empty v-if="!loading && list.length === 0" description="购物车空空如也" data-testid="cart-empty" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { TableInstance } from 'element-plus'
import {
  listCartApi, updateCartQtyApi, deleteCartItemApi, batchDeleteCartApi, selectCartItemApi, createOrderApi,
} from '@/api'
import type { CartItem } from '@/types'

const router = useRouter()
const loading = ref(false)
const list = ref<CartItem[]>([])
const total = ref(0)
const tableRef = ref<TableInstance>()
const query = reactive({ page: 1, page_size: 10 })
const selectedIds = ref<number[]>([])

const selectedTotal = computed(() =>
  list.value
    .filter((i) => selectedIds.value.includes(i.id))
    .reduce((sum, i) => sum + i.goods.price * i.quantity, 0),
)

async function fetchList() {
  loading.value = true
  try {
    const data = await listCartApi({ ...query })
    list.value = data.list
    total.value = data.total
    selectedIds.value = data.list.filter((i) => i.selected).map((i) => i.id)
  } catch {
    /* 请求失败已由拦截器提示 */
  } finally {
    loading.value = false
  }
}

function handleSelectionChange(rows: CartItem[]) {
  selectedIds.value = rows.map((r) => r.id)
}

async function handleQtyChange(row: CartItem, val: number) {
  try {
    await updateCartQtyApi(row.id, val)
    ElMessage.success('数量已更新')
  } catch {
    fetchList() // 失败时回滚
  }
}

async function handleDelete(row: CartItem) {
  try {
    await ElMessageBox.confirm(`确定从购物车删除【${row.goods.name}】吗？`, '删除确认', {
      confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning',
    })
  } catch {
    return
  }
  await deleteCartItemApi(row.id)
  ElMessage.success('删除成功')
  fetchList()
}

async function handleBatchDelete() {
  if (selectedIds.value.length === 0) {
    ElMessage.warning('请先勾选要删除的商品')
    return
  }
  try {
    await ElMessageBox.confirm(`确定删除选中的 ${selectedIds.value.length} 件商品吗？`, '批量删除', {
      confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning',
    })
  } catch {
    return
  }
  await batchDeleteCartApi(selectedIds.value)
  ElMessage.success('批量删除成功')
  fetchList()
}

async function handleCreateOrder() {
  if (selectedIds.value.length === 0) {
    ElMessage.warning('请先勾选要下单的商品')
    return
  }
  try {
    const order = await createOrderApi(selectedIds.value)
    ElMessage.success(`订单生成成功：${order.order_no}`)
    router.push('/my-orders')
  } catch {
    /* 后端已提示（库存不足等） */
  }
}

onMounted(fetchList)
</script>

<style scoped>
.toolbar {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}
.selected-info {
  margin-left: auto;
  font-size: 14px;
}
.total {
  color: #f56c6c;
  font-size: 18px;
  font-weight: bold;
}
.goods-cell {
  display: flex;
  gap: 10px;
  align-items: center;
}
.goods-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.goods-name {
  font-weight: bold;
}
.goods-cat {
  font-size: 12px;
  color: #909399;
}
.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
.img-placeholder {
  width: 60px;
  height: 60px;
  background: #f5f7fa;
  color: #c0c4cc;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}
</style>
