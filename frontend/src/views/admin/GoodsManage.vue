<template>
  <div class="page" data-testid="goods-manage-page">
    <el-card shadow="never">
      <!-- 查询区 -->
      <div class="toolbar">
        <el-input
          v-model="query.name"
          placeholder="商品名称"
          clearable
          style="width: 180px"
          data-testid="goods-name-search-input"
          @keyup.enter="handleSearch"
        />
        <el-input
          v-model="query.category"
          placeholder="商品分类"
          clearable
          style="width: 180px"
          data-testid="goods-category-search-input"
          @keyup.enter="handleSearch"
        />
        <el-button type="primary" data-testid="goods-search-btn" @click="handleSearch">查询</el-button>
        <el-button data-testid="goods-reset-btn" @click="handleReset">重置</el-button>
        <el-button type="success" data-testid="goods-add-btn" @click="openDialog()">
          <el-icon><Plus /></el-icon> 新增商品
        </el-button>
      </div>

      <!-- 表格 -->
      <el-table :data="list" v-loading="loading" border data-testid="goods-table" stripe>
        <el-table-column prop="id" label="编号" width="80" data-testid="goods-col-id" />
        <el-table-column prop="name" label="商品名称" min-width="140" data-testid="goods-col-name" />
        <el-table-column prop="category" label="分类" width="120" data-testid="goods-col-category" />
        <el-table-column label="图片" width="90" data-testid="goods-col-image">
          <template #default="{ row }">
            <el-image :src="row.image_url || ''" style="width: 50px; height: 50px" fit="cover">
              <template #error><div class="img-placeholder">无图</div></template>
            </el-image>
          </template>
        </el-table-column>
        <el-table-column prop="price" label="单价" width="100" data-testid="goods-col-price">
          <template #default="{ row }">¥{{ row.price }}</template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="90" data-testid="goods-col-stock" />
        <el-table-column label="状态" width="100" data-testid="goods-col-status">
          <template #default="{ row }">
            <el-tag :type="row.status === 'on' ? 'success' : 'info'" :data-testid="`goods-status-tag-${row.id}`">
              {{ row.status === 'on' ? '上架' : '下架' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="160" show-overflow-tooltip />
        <el-table-column label="操作" width="260" fixed="right" data-testid="goods-col-actions">
          <template #default="{ row }">
            <el-button size="small" type="primary" link :data-testid="`goods-edit-btn-${row.id}`" @click="openDialog(row as Goods)">编辑</el-button>
            <el-button
              size="small"
              :type="row.status === 'on' ? 'warning' : 'success'"
              link
              :data-testid="`goods-toggle-btn-${row.id}`"
              @click="handleToggle(row as Goods)"
            >{{ row.status === 'on' ? '下架' : '上架' }}</el-button>
            <el-button size="small" type="danger" link :data-testid="`goods-delete-btn-${row.id}`" @click="handleDelete(row as Goods)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="query.page"
          v-model:page-size="query.page_size"
          :total="total"
          :page-sizes="[5, 10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          data-testid="goods-pagination"
          @size-change="fetchList"
          @current-change="fetchList"
        />
      </div>
    </el-card>

    <!-- 新增/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑商品' : '新增商品'"
      width="560px"
      data-testid="goods-dialog"
      @close="resetForm"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px" data-testid="goods-form">
        <el-form-item label="商品名称" prop="name" data-testid="goods-name-form-item">
          <el-input v-model="form.name" data-testid="goods-name-input" placeholder="请输入商品名称" />
        </el-form-item>
        <el-form-item label="商品分类" prop="category" data-testid="goods-category-form-item">
          <el-input v-model="form.category" data-testid="goods-category-input" placeholder="请输入分类" />
        </el-form-item>
        <el-form-item label="图片地址" prop="image_url">
          <el-input v-model="form.image_url" data-testid="goods-image-input" placeholder="图片 URL（可选）" />
        </el-form-item>
        <el-form-item label="单价" prop="price" data-testid="goods-price-form-item">
          <el-input-number v-model="form.price" :min="0" :precision="2" data-testid="goods-price-input" style="width: 100%" />
        </el-form-item>
        <el-form-item label="库存数量" prop="stock" data-testid="goods-stock-form-item">
          <el-input-number v-model="form.stock" :min="0" :step="1" data-testid="goods-stock-input" style="width: 100%" />
        </el-form-item>
        <el-form-item label="上架状态" prop="status">
          <el-switch
            v-model="form.status"
            active-value="on"
            inactive-value="off"
            active-text="上架"
            inactive-text="下架"
            data-testid="goods-status-switch"
          />
        </el-form-item>
        <el-form-item label="商品描述" prop="description">
          <el-input v-model="form.description" type="textarea" :rows="2" data-testid="goods-description-input" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button data-testid="goods-dialog-cancel-btn" @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" data-testid="goods-dialog-submit-btn" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox, FormInstance, FormRules } from 'element-plus'
import {
  listGoodsApi, createGoodsApi, updateGoodsApi, deleteGoodsApi, toggleGoodsStatusApi,
} from '@/api'
import type { Goods } from '@/types'

const loading = ref(false)
const submitting = ref(false)
const list = ref<Goods[]>([])
const total = ref(0)

const query = reactive({ name: '', category: '', page: 1, page_size: 10 })

const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref<FormInstance>()
const form = reactive<Partial<Goods>>({
  name: '', category: '', image_url: '', price: 0, stock: 0, status: 'on', description: '',
})
const editId = ref<number | null>(null)

const rules: FormRules = {
  name: [{ required: true, message: '请输入商品名称', trigger: 'blur' }],
  category: [{ required: true, message: '请输入商品分类', trigger: 'blur' }],
  price: [
    { required: true, message: '请输入单价', trigger: 'blur' },
    { validator: (_r, v, cb) => (v < 0 ? cb(new Error('单价不能为负数')) : cb()), trigger: 'blur' },
  ],
  stock: [
    { required: true, message: '请输入库存', trigger: 'blur' },
    { validator: (_r, v, cb) => (v < 0 ? cb(new Error('库存不能为负数')) : cb()), trigger: 'blur' },
  ],
}

async function fetchList() {
  loading.value = true
  try {
    const data = await listGoodsApi({ ...query })
    list.value = data.list
    total.value = data.total
  } catch {
    /* 请求失败已由拦截器提示 */
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  query.page = 1
  fetchList()
}
function handleReset() {
  query.name = ''
  query.category = ''
  query.page = 1
  fetchList()
}

function openDialog(row?: Goods) {
  resetForm()
  if (row) {
    isEdit.value = true
    editId.value = row.id
    Object.assign(form, row)
  } else {
    isEdit.value = false
    editId.value = null
  }
  dialogVisible.value = true
}

function resetForm() {
  Object.assign(form, { name: '', category: '', image_url: '', price: 0, stock: 0, status: 'on', description: '' })
  formRef.value?.resetFields()
}

async function handleSubmit() {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (isEdit.value && editId.value) {
      await updateGoodsApi(editId.value, form)
      ElMessage.success('商品更新成功')
    } else {
      await createGoodsApi(form)
      ElMessage.success('商品新增成功')
    }
    dialogVisible.value = false
    fetchList()
  } finally {
    submitting.value = false
  }
}

async function handleToggle(row: Goods) {
  const target = row.status === 'on' ? 'off' : 'on'
  await toggleGoodsStatusApi(row.id, target as 'on' | 'off')
  ElMessage.success(target === 'on' ? '已上架' : '已下架')
  fetchList()
}

async function handleDelete(row: Goods) {
  try {
    await ElMessageBox.confirm(`确定删除商品【${row.name}】吗？`, '删除确认', {
      confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning',
    })
  } catch {
    return // 用户取消
  }
  try {
    await deleteGoodsApi(row.id)
    ElMessage.success('删除成功')
    fetchList()
  } catch {
    /* 后端已通过拦截器提示 */
  }
}

onMounted(fetchList)
</script>

<style scoped>
.page {
  height: 100%;
}
.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
.pagination {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}
.img-placeholder {
  width: 50px;
  height: 50px;
  background: #f5f7fa;
  color: #c0c4cc;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}
</style>
