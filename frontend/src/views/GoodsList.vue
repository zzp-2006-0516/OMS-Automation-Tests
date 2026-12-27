<template>
  <div class="page" data-testid="goods-list-page">
    <el-card shadow="never">
      <div class="toolbar">
        <el-input v-model="query.name" placeholder="搜索商品名称" clearable style="width:220px" data-testid="goods-list-name-input" @keyup.enter="handleSearch" />
        <el-input v-model="query.category" placeholder="搜索分类" clearable style="width:200px" data-testid="goods-list-category-input" @keyup.enter="handleSearch" />
        <el-button type="primary" data-testid="goods-list-search-btn" @click="handleSearch">搜索</el-button>
        <el-button data-testid="goods-list-reset-btn" @click="handleReset">重置</el-button>
        <el-button type="warning" data-testid="goods-list-goto-cart-btn" @click="$router.push('/cart')">
          <el-icon><ShoppingCart /></el-icon> 去购物车
        </el-button>
      </div>

      <div v-loading="loading" class="goods-grid" data-testid="goods-grid">
        <el-card v-for="item in list" :key="item.id" shadow="hover" class="goods-card" :data-testid="`goods-card-${item.id}`">
          <el-image :src="item.image_url || ''" class="goods-img" fit="cover">
            <template #error><div class="img-placeholder">暂无图片</div></template>
          </el-image>
          <div class="goods-body">
            <div class="goods-name" :data-testid="`goods-list-name-${item.id}`">{{ item.name }}</div>
            <div class="goods-meta">
              <el-tag size="small" type="info">{{ item.category }}</el-tag>
              <el-tag v-if="item.status !== 'on'" size="small" type="warning" :data-testid="`goods-list-off-tag-${item.id}`">已下架</el-tag>
              <el-tag v-else-if="item.stock === 0" size="small" type="danger" :data-testid="`goods-list-out-tag-${item.id}`">缺货</el-tag>
            </div>
            <div class="goods-price" :data-testid="`goods-list-price-${item.id}`">¥{{ item.price }}</div>
            <div class="goods-stock">库存：{{ item.stock }}</div>
            <div class="goods-actions">
              <el-input-number
                v-model="qtyMap[item.id]"
                :min="1"
                :max="Math.max(item.stock, 1)"
                size="small"
                :data-testid="`goods-list-qty-${item.id}`"
                :disabled="item.status !== 'on' || item.stock === 0"
              />
              <el-button
                type="primary"
                size="small"
                :data-testid="`goods-list-add-btn-${item.id}`"
                :disabled="item.status !== 'on' || item.stock === 0"
                @click="handleAdd(item)"
              >加入购物车</el-button>
            </div>
          </div>
        </el-card>
        <el-empty v-if="!loading && list.length === 0" description="没有找到商品" data-testid="goods-list-empty" />
      </div>

      <div class="pagination">
        <el-pagination
          v-model:current-page="query.page" v-model:page-size="query.page_size" :total="total"
          :page-sizes="[8,12,24]" layout="total, sizes, prev, pager, next" data-testid="goods-list-pagination"
          @size-change="fetchList" @current-change="fetchList"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { listGoodsApi, addToCartApi } from '@/api'
import type { Goods } from '@/types'

const loading = ref(false)
const list = ref<Goods[]>([])
const total = ref(0)
const query = reactive({ name: '', category: '', page: 1, page_size: 8 })
const qtyMap = ref<Record<number, number>>({})

async function fetchList() {
  loading.value = true
  try {
    const data = await listGoodsApi({ ...query })
    list.value = data.list
    total.value = data.total
    list.value.forEach((g) => { if (!(g.id in qtyMap.value)) qtyMap.value[g.id] = 1 })
  } catch {
    /* 请求失败已由拦截器提示，保持当前列表 */
  } finally {
    loading.value = false
  }
}
function handleSearch() { query.page = 1; fetchList() }
function handleReset() { query.name = ''; query.category = ''; query.page = 1; fetchList() }

async function handleAdd(item: Goods) {
  try {
    await addToCartApi(item.id, qtyMap.value[item.id] || 1)
    ElMessage.success(`已将【${item.name}】加入购物车`)
  } catch {
    /* 后端已提示：下架/超库存等 */
  }
}

onMounted(fetchList)
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; flex-wrap: wrap; }
.goods-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 16px; min-height: 200px; }
.goods-card { padding: 0; overflow: hidden; }
.goods-img { width: 100%; height: 160px; }
.goods-body { padding: 10px; }
.goods-name { font-weight: bold; font-size: 15px; margin-bottom: 6px; }
.goods-meta { display: flex; gap: 6px; margin-bottom: 6px; }
.goods-price { color: #f56c6c; font-size: 18px; font-weight: bold; }
.goods-stock { font-size: 12px; color: #909399; margin: 4px 0 8px; }
.goods-actions { display: flex; gap: 8px; align-items: center; }
.pagination { margin-top: 16px; display: flex; justify-content: flex-end; }
.img-placeholder { width: 100%; height: 160px; background: #f5f7fa; color: #c0c4cc; display: flex; align-items: center; justify-content: center; }
</style>
