<template>
  <div class="page" data-testid="warehouse-manage-page">
    <el-card shadow="never">
      <div class="toolbar">
        <el-input v-model="query.name" placeholder="仓库名称" clearable style="width: 180px"
          data-testid="warehouse-name-search-input" @keyup.enter="handleSearch" />
        <el-input v-model="query.code" placeholder="仓库编码" clearable style="width: 180px"
          data-testid="warehouse-code-search-input" @keyup.enter="handleSearch" />
        <el-select v-model="query.status" placeholder="状态" clearable style="width: 130px"
          data-testid="warehouse-status-search-select">
          <el-option label="启用" value="enabled" />
          <el-option label="停用" value="disabled" />
        </el-select>
        <el-button type="primary" data-testid="warehouse-search-btn" @click="handleSearch">查询</el-button>
        <el-button data-testid="warehouse-reset-btn" @click="handleReset">重置</el-button>
        <el-button type="success" data-testid="warehouse-add-btn" @click="openDialog()">
          <el-icon><Plus /></el-icon> 新增仓库
        </el-button>
      </div>

      <el-table :data="list" v-loading="loading" border data-testid="warehouse-table" stripe>
        <el-table-column prop="id" label="编号" width="80" data-testid="warehouse-col-id" />
        <el-table-column prop="code" label="仓库编码" width="120" data-testid="warehouse-col-code" />
        <el-table-column prop="name" label="仓库名称" min-width="140" data-testid="warehouse-col-name" />
        <el-table-column prop="location" label="所在位置" min-width="160" data-testid="warehouse-col-location" />
        <el-table-column prop="capacity" label="容量" width="100" data-testid="warehouse-col-capacity" />
        <el-table-column label="状态" width="100" data-testid="warehouse-col-status">
          <template #default="{ row }">
            <el-tag :type="row.status === 'enabled' ? 'success' : 'info'" :data-testid="`warehouse-status-tag-${row.id}`">
              {{ row.status === 'enabled' ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="240" fixed="right" data-testid="warehouse-col-actions">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :data-testid="`warehouse-edit-btn-${row.id}`" @click="openDialog(row as Warehouse)">编辑</el-button>
            <el-button size="small" :type="row.status === 'enabled' ? 'warning' : 'success'" link
              :data-testid="`warehouse-toggle-btn-${row.id}`" @click="handleToggle(row as Warehouse)">
              {{ row.status === 'enabled' ? '停用' : '启用' }}
            </el-button>
            <el-button size="small" type="danger" link :data-testid="`warehouse-delete-btn-${row.id}`" @click="handleDelete(row as Warehouse)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="query.page" v-model:page-size="query.page_size"
          :total="total" :page-sizes="[5, 10, 20, 50]" layout="total, sizes, prev, pager, next, jumper"
          data-testid="warehouse-pagination" @size-change="fetchList" @current-change="fetchList" />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑仓库' : '新增仓库'" width="520px"
      data-testid="warehouse-dialog" @close="resetForm">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" data-testid="warehouse-form">
        <el-form-item label="仓库编码" prop="code" data-testid="warehouse-code-form-item">
          <el-input v-model="form.code" data-testid="warehouse-code-input" placeholder="如 WH004" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="仓库名称" prop="name" data-testid="warehouse-name-form-item">
          <el-input v-model="form.name" data-testid="warehouse-name-input" placeholder="请输入仓库名称" />
        </el-form-item>
        <el-form-item label="所在位置" prop="location">
          <el-input v-model="form.location" data-testid="warehouse-location-input" placeholder="请输入所在位置（可选）" />
        </el-form-item>
        <el-form-item label="容量" prop="capacity" data-testid="warehouse-capacity-form-item">
          <el-input-number v-model="form.capacity" :min="0" data-testid="warehouse-capacity-input" style="width: 100%" />
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-switch v-model="form.status" active-value="enabled" inactive-value="disabled"
            active-text="启用" inactive-text="停用" data-testid="warehouse-status-switch" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button data-testid="warehouse-dialog-cancel-btn" @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" data-testid="warehouse-dialog-submit-btn" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox, FormInstance, FormRules } from 'element-plus'
import {
  listWarehousesApi, createWarehouseApi, updateWarehouseApi, toggleWarehouseApi, deleteWarehouseApi,
} from '@/api'
import type { Warehouse } from '@/types'

const loading = ref(false)
const submitting = ref(false)
const list = ref<Warehouse[]>([])
const total = ref(0)
const query = reactive({ name: '', code: '', status: '', page: 1, page_size: 10 })

const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const form = reactive<Partial<Warehouse>>({ code: '', name: '', location: '', capacity: 0, status: 'enabled' })
const editId = ref<number | null>(null)

const rules: FormRules = {
  code: [{ required: true, message: '请输入仓库编码', trigger: 'blur' }],
  name: [{ required: true, message: '请输入仓库名称', trigger: 'blur' }],
  capacity: [{ validator: (_r, v, cb) => (v < 0 ? cb(new Error('容量不能为负数')) : cb()), trigger: 'blur' }],
}

async function fetchList() {
  loading.value = true
  try {
    const data = await listWarehousesApi({ ...query })
    list.value = data.list
    total.value = data.total
  } catch { /* 拦截器已提示 */ } finally { loading.value = false }
}
function handleSearch() { query.page = 1; fetchList() }
function handleReset() { query.name = ''; query.code = ''; query.status = ''; query.page = 1; fetchList() }

function openDialog(row?: Warehouse) {
  resetForm()
  if (row) { isEdit.value = true; editId.value = row.id; Object.assign(form, row) }
  else { isEdit.value = false; editId.value = null }
  dialogVisible.value = true
}
function resetForm() {
  Object.assign(form, { code: '', name: '', location: '', capacity: 0, status: 'enabled' })
  formRef.value?.resetFields()
}
async function handleSubmit() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (isEdit.value && editId.value) { await updateWarehouseApi(editId.value, form); ElMessage.success('仓库更新成功') }
    else { await createWarehouseApi(form); ElMessage.success('仓库新增成功') }
    dialogVisible.value = false
    fetchList()
  } finally { submitting.value = false }
}
async function handleToggle(row: Warehouse) {
  const target = row.status === 'enabled' ? 'disabled' : 'enabled'
  await toggleWarehouseApi(row.id, target)
  ElMessage.success(target === 'enabled' ? '已启用' : '已停用')
  fetchList()
}
async function handleDelete(row: Warehouse) {
  try { await ElMessageBox.confirm(`确定删除仓库【${row.name}】吗？`, '删除确认', {
    confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning',
  }) } catch { return }
  try { await deleteWarehouseApi(row.id); ElMessage.success('删除成功'); fetchList() } catch { /* 拦截器已提示 */ }
}

onMounted(fetchList)
</script>

<style scoped>
.page { height: 100%; }
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; flex-wrap: wrap; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
</style>
