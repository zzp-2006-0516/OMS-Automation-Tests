<template>
  <div class="page" data-testid="report-view-page">
    <el-row :gutter="16">
      <el-col :span="6" v-for="card in statCards" :key="card.key">
        <el-card shadow="hover" class="stat-card" :data-testid="`report-card-${card.key}`">
          <div class="stat-label">{{ card.label }}</div>
          <div class="stat-value" :data-testid="`report-value-${card.key}`">{{ summary[card.key] }}</div>
          <div class="stat-unit">{{ card.unit }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="12">
        <el-card shadow="never" data-testid="report-dist-card">
          <template #header>各仓库库存分布</template>
          <div v-for="row in summary.warehouse_distribution" :key="row.name" class="dist-row"
            :data-testid="`report-dist-${row.name}`">
            <span class="dist-name">{{ row.name }}</span>
            <el-progress :percentage="distPercent(row.quantity)" :stroke-width="16" />
            <span class="dist-qty">{{ row.quantity }}</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="never" data-testid="report-overview-card">
          <template #header>运营概览</template>
          <ul class="overview-list">
            <li><span>累计入库量</span><b data-testid="report-overview-inbound">{{ summary.total_inbound }}</b></li>
            <li><span>累计出库量</span><b data-testid="report-overview-outbound">{{ summary.total_outbound }}</b></li>
            <li><span>当前库存总量</span><b data-testid="report-overview-stock">{{ summary.total_stock }}</b></li>
            <li><span>库存预警条目</span><b data-testid="report-overview-warning">{{ summary.warning_count }}</b></li>
            <li><span>仓库数量</span><b data-testid="report-overview-warehouses">{{ summary.warehouse_count }}</b></li>
            <li><span>商品种类</span><b data-testid="report-overview-goods">{{ summary.goods_count }}</b></li>
          </ul>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { reportApi } from '@/api'
import type { ReportSummary } from '@/types'

const summary = reactive<ReportSummary>({
  total_inbound: 0, total_outbound: 0, total_stock: 0, warning_count: 0,
  warehouse_count: 0, goods_count: 0, warehouse_distribution: [],
})
const statCards = [
  { key: 'total_inbound', label: '累计入库', unit: '件' },
  { key: 'total_outbound', label: '累计出库', unit: '件' },
  { key: 'total_stock', label: '当前库存', unit: '件' },
  { key: 'warning_count', label: '库存预警', unit: '项' },
] as const
const maxDist = ref(1)

function distPercent(q: number) {
  return maxDist.value ? Math.round(q / maxDist.value * 100) : 0
}
async function load() {
  try {
    const data = await reportApi()
    Object.assign(summary, data)
    maxDist.value = Math.max(1, ...data.warehouse_distribution.map(d => d.quantity))
  } catch { /* 拦截器已提示 */ }
}
onMounted(load)
</script>

<style scoped>
.page { height: 100%; }
.stat-card { text-align: center; }
.stat-label { color: #909399; font-size: 14px; }
.stat-value { font-size: 30px; font-weight: bold; color: #409eff; margin: 8px 0; }
.stat-unit { color: #c0c4cc; font-size: 12px; }
.dist-row { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
.dist-name { width: 90px; flex-shrink: 0; }
.dist-qty { width: 50px; text-align: right; font-weight: bold; }
.overview-list { list-style: none; padding: 0; margin: 0; }
.overview-list li { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #f0f0f0; }
.overview-list li b { color: #303133; }
</style>
