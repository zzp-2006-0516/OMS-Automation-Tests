<template>
  <div class="page" data-testid="outbound-manage-page">
    <el-card shadow="never">
      <div class="toolbar">
        <el-input v-model="query.keyword" placeholder="出库单号/商品名称" clearable style="width: 220px"
          data-testid="outbound-keyword-search-input" @keyup.enter="handleSearch" />
        <el-select v-model="query.status" placeholder="状态" clearable style="width: 140px"
          data-testid="outbound-status-search-select">
          <el-option label="待出库" value="pending" />
          <el-option label="已出库" value="confirmed" />
        </el-select>
        <el-button type="primary" data-testid="outbound-search-btn" @click="handleSearch">查询</el-button>
        <el-button data-testid="outbound-reset-btn" @click="handleReset">重置</el-button>
        <el-button type="success" data-testid="outbound-add-btn" @click="openDialog()">
          <el-icon><Plus /></el-icon> 新增出库单
        </el-button>
      </div>

      <el-table :data="list" v-loading="loading" border data-testid="outbound-table" stripe>
        <el-table-column prop="id" label="编号" width="70" data-testid="outbound-col-id" />
        <el-table-column prop="outbound_no" label="出库单号" min-width="180" data-testid="outbound-col-no" />
        <el-table-column prop="goods_name" label="商品" min-width="130" data-testid="outbound-col-goods" />
        <el-table-column prop="warehouse_name" label="仓库" min-width="120" data-testid="outbound-col-warehouse" />
        <el-table-column prop="quantity" label="数量" width="90" data-testid="outbound-col-qty" />
        <el-table-column prop="operator" label="经办人" width="100" data-testid="outbound-col-operator" />
        <el-table-column label="状态" width="100" data-testid="outbound-col-status">
          <template #default="{ row }">
            <el-tag :type="row.status === 'confirmed' ? 'success' : 'warning'" :data-testid="`outbound-status-tag-${row.id}`">
              {{ row.status === 'confirmed' ? '已出库' : '待出库' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="140" show-overflow-tooltip />
        <el-table-column label="操作" width="90" fixed="right" data-testid="outbound-col-actions">
          <template #default="{ row }">
            <el-button size="small" type="danger" link :data-testid="`outbound-delete-btn-${row.id}`" @click="handleDelete(row as OutboundOrder)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="query.page" v-model:page-size="query.page_size"
          :total="total" :page-sizes="[5, 10, 20, 50]" layout="total, sizes, prev, pager, next, jumper"
          data-testid="outbound-pagination" @size-change="fetchList" @current-change="fetchList" />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" title="新增出库单" width="520px"
      data-testid="outbound-dialog" @close="resetForm">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" data-testid="outbound-form">
        <el-form-item label="商品" prop="goods_id" data-testid="outbound-goods-form-item">
          <el-select v-model="form.goods_id" placeholder="请选择商品" style="width: 100%"
            data-testid="outbound-goods-select" filterable @change="onGoodsChange">
            <el-option v-for="g in goodsOptions" :key="g.id" :label="g.name" :value="g.id"
              :data-testid="`outbound-goods-option-${g.id}`" />
          </el-select>
        </el-form-item>
        <el-form-item label="仓库" prop="warehouse_id" data-testid="outbound-warehouse-form-item">
          <el-select v-model="form.warehouse_id" placeholder="请选择仓库" style="width: 100%"
            data-testid="outbound-warehouse-select" filterable @change="onWarehouseChange">
            <el-option v-for="w in warehouseOptions" :key="w.id" :label="w.name" :value="w.id"
              :data-testid="`outbound-warehouse-option-${w.id}`" />
          </el-select>
        </el-form-item>
        <el-form-item label="可用库存">
          <span data-testid="outbound-available-stock" class="stock-hint">{{ availableStock }}</span>
        </el-form-item>
        <el-form-item label="出库数量" prop="quantity" data-testid="outbound-qty-form-item">
          <el-input v-model.number="form.quantity" data-testid="outbound-qty-input" placeholder="请输入数量（>=1）" />
        </el-form-item>
        <el-form-item label="经办人" prop="operator">
          <el-input v-model="form.operator" data-testid="outbound-operator-input" placeholder="经办人" />
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="form.remark" type="textarea" :rows="2" data-testid="outbound-remark-input" placeholder="备注（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button data-testid="outbound-dialog-cancel-btn" @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" data-testid="outbound-dialog-submit-btn" @click="handleSubmit">确定出库</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox, FormInstance, FormRules } from 'element-plus'
import {
  listOutboundsApi, createOutboundApi, deleteOutboundApi, listGoodsApi, allWarehousesApi, listInventoryApi,
} from '@/api'
import type { OutboundOrder, Goods, Warehouse, Inventory } from '@/types'

const loading = ref(false)
const submitting = ref(false)
const list = ref<OutboundOrder[]>([])
const total = ref(0)
const query = reactive({ keyword: '', status: '', page: 1, page_size: 10 })
const goodsOptions = ref<Goods[]>([])
const warehouseOptions = ref<Warehouse[]>([])
const inventoryRows = ref<Inventory[]>([])
const availableStock = ref<number | string>('请先选择商品和仓库')

const dialogVisible = ref(false)
const formRef = ref<FormInstance>()
const form = reactive({ goods_id: null as number | null, warehouse_id: null as number | null,
  quantity: 1 as number | string, operator: 'admin', remark: '' })

const rules: FormRules = {
  goods_id: [{ required: true, message: '请选择商品', trigger: 'change' }],
  warehouse_id: [{ required: true, message: '请选择仓库', trigger: 'change' }],
  quantity: [
    { required: true, message: '请输入出库数量', trigger: 'blur' },
    { validator: (_r, v, cb) => (Number(v) < 1 ? cb(new Error('出库数量必须>=1')) : cb()), trigger: 'blur' },
  ],
}

async function fetchList() {
  loading.value = true
  try {
    const data = await listOutboundsApi({ ...query })
    list.value = data.list
    total.value = data.total
  } catch { /* 拦截器已提示 */ } finally { loading.value = false }
}
async function loadOptions() {
  try {
    const [g, w, inv] = await Promise.all([
      listGoodsApi({ page: 1, page_size: 100, status: 'on' }),
      allWarehousesApi(),
      listInventoryApi({ page: 1, page_size: 100 }),
    ])
    goodsOptions.value = g.list
    warehouseOptions.value = w
    inventoryRows.value = inv.list
  } catch { /* 拦截器已提示 */ }
}
function refreshStock() {
  if (!form.goods_id || !form.warehouse_id) { availableStock.value = '请先选择商品和仓库'; return }
  const row = inventoryRows.value.find(i => i.goods_id === form.goods_id && i.warehouse_id === form.warehouse_id)
  availableStock.value = row ? row.quantity : 0
}
function onGoodsChange() { refreshStock() }
function onWarehouseChange() { refreshStock() }
function handleSearch() { query.page = 1; fetchList() }
function handleReset() { query.keyword = ''; query.status = ''; query.page = 1; fetchList() }

function openDialog() { resetForm(); dialogVisible.value = true }
function resetForm() {
  Object.assign(form, { goods_id: null, warehouse_id: null, quantity: 1, operator: 'admin', remark: '' })
  availableStock.value = '请先选择商品和仓库'
  formRef.value?.resetFields()
}
async function handleSubmit() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    await createOutboundApi({
      goods_id: form.goods_id as number, warehouse_id: form.warehouse_id as number,
      quantity: Number(form.quantity), operator: form.operator, remark: form.remark,
    })
    ElMessage.success('出库成功，库存已减少')
    dialogVisible.value = false
    fetchList()
  } catch { /* 拦截器已提示错误 */ } finally { submitting.value = false }
}
async function handleDelete(row: OutboundOrder) {
  try { await ElMessageBox.confirm(`确定删除出库单【${row.outbound_no}】吗？`, '删除确认', {
    confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning',
  }) } catch { return }
  try { await deleteOutboundApi(row.id); ElMessage.success('删除成功'); fetchList() } catch { /* 已提示 */ }
}

onMounted(() => { fetchList(); loadOptions() })
</script>

<style scoped>
.page { height: 100%; }
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; flex-wrap: wrap; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
.stock-hint { font-weight: bold; color: #409eff; }
</style>
