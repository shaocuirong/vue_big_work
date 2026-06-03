<template>
  <div class="stats-page">
    <h2 class="page-title">学科分布统计</h2>
    <p class="page-desc">探索论文数据的分布特征与趋势变化</p>

    <!-- Filter Bar -->
    <div class="filter-bar">
      <div class="filter-row">
        <span class="filter-label">学科</span>
        <el-select v-model="filters.discipline" placeholder="全部学科" clearable size="small" @change="applyFilters">
          <el-option v-for="d in allDisciplines" :key="d.value" :label="d.label" :value="d.value" />
        </el-select>
      </div>
      <div class="filter-row">
        <span class="filter-label">年份</span>
        <el-input-number v-model="filters.year_from" :min="1900" :max="2026" placeholder="起始" size="small" controls-position="right" class="year-input" @change="applyFilters" />
        <span class="filter-sep">—</span>
        <el-input-number v-model="filters.year_to" :min="1900" :max="2026" placeholder="结束" size="small" controls-position="right" class="year-input" @change="applyFilters" />
      </div>
      <div class="filter-row">
        <span class="filter-label">重要程度</span>
        <el-select v-model="filters.importance_min" placeholder="不限" size="small" class="importance-select" @change="applyFilters">
          <el-option label="不限" :value="null" />
          <el-option label=">= 1 星" :value="1" />
          <el-option label=">= 2 星" :value="2" />
          <el-option label=">= 3 星" :value="3" />
          <el-option label=">= 4 星" :value="4" />
          <el-option label="5 星" :value="5" />
        </el-select>
      </div>
      <div class="filter-row">
        <el-link type="default" :underline="false" class="clear-btn" @click="clearFilters">清除筛选</el-link>
      </div>
    </div>

    <!-- Loading / Error -->
    <LoadingSpinner v-if="store.loading" />
    <ErrorDisplay v-else-if="store.error" :message="store.error" @retry="applyFilters" />

    <!-- Dashboard -->
    <template v-else>
      <!-- Summary Stat Cards -->
      <div class="stat-cards">
        <div class="stat-card">
          <div class="sc-icon" style="background: #e8f5e9; color: #2e7d32;">
            <el-icon :size="22"><Document /></el-icon>
          </div>
          <div class="sc-info">
            <span class="sc-num">{{ totalCount }}</span>
            <span class="sc-label">筛选论文数</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="sc-icon" style="background: #e3f2fd; color: #1565c0;">
            <el-icon :size="22"><Grid /></el-icon>
          </div>
          <div class="sc-info">
            <span class="sc-num">{{ disciplineCount }}</span>
            <span class="sc-label">学科数量</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="sc-icon" style="background: #fff3e0; color: #e65100;">
            <el-icon :size="22"><TrendCharts /></el-icon>
          </div>
          <div class="sc-info">
            <span class="sc-num">{{ peakYear }}</span>
            <span class="sc-label">高峰年份</span>
          </div>
        </div>
        <div class="stat-card">
          <div class="sc-icon" style="background: #f3e5f5; color: #6a1b9a;">
            <el-icon :size="22"><Collection /></el-icon>
          </div>
          <div class="sc-info">
            <span class="sc-num">{{ keywordCount }}</span>
            <span class="sc-label">关键词数</span>
          </div>
        </div>
      </div>

      <!-- Charts Row 1: Pie + Bar -->
      <div class="charts-row">
        <div class="chart-card">
          <div class="chart-card-header">学科论文分布</div>
          <div ref="pieRef" class="chart-box"></div>
        </div>
        <div class="chart-card">
          <div class="chart-card-header">年度发表趋势</div>
          <div ref="barRef" class="chart-box"></div>
        </div>
      </div>

      <!-- Charts Row 2: Tag Cloud -->
      <div class="charts-row full-width">
        <div class="chart-card">
          <div class="chart-card-header">热门关键词</div>
          <div ref="cloudRef" class="chart-box cloud-box"></div>
        </div>
      </div>

      <!-- Data Scope Description -->
      <div class="data-scope">
        <el-icon><InfoFilled /></el-icon>
        <span>
          数据范围：
          <strong>{{ dataScopeText }}</strong>
          &mdash; 共 {{ totalCount }} 篇论文，{{ disciplineCount }} 个学科，{{ keywordCount }} 个关键词
        </span>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useStatsStore } from '@/stores/stats'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import ErrorDisplay from '@/components/common/ErrorDisplay.vue'
import { Document, Grid, TrendCharts, Collection, InfoFilled } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'

const store = useStatsStore()

const allDisciplines = [
  { value: 'Computer Science', label: '计算机科学' },
  { value: 'Physics', label: '物理学' },
  { value: 'Mathematics', label: '数学' },
  { value: 'Biology', label: '生物学' },
  { value: 'Chemistry', label: '化学' },
  { value: 'Humanities', label: '人文学科' },
  { value: 'Engineering', label: '工程学' },
]

const disciplineColorMap = {
  'Computer Science': '#43a047',
  'Physics': '#1e88e5',
  'Mathematics': '#8e24aa',
  'Biology': '#e53935',
  'Chemistry': '#fb8c00',
  'Humanities': '#3949ab',
  'Engineering': '#00897b',
}

const filters = reactive({
  discipline: '',
  year_from: null,
  year_to: null,
  importance_min: null,
})

// Refs for charts
const pieRef = ref(null)
const barRef = ref(null)
const cloudRef = ref(null)
let pieChart = null
let barChart = null
let cloudChart = null

// Computed stats
const totalCount = computed(() => {
  const disc = store.disciplineData
  if (!disc || !disc.length) return 0
  return disc.reduce((sum, d) => sum + (d.value || d.count || 0), 0)
})

const disciplineCount = computed(() => {
  const disc = store.disciplineData
  if (!disc) return 0
  return disc.filter(d => (d.value || d.count) > 0).length
})

const peakYear = computed(() => {
  const trends = store.yearTrendData
  if (!trends || !trends.length) return '-'
  let max = 0
  let peak = '-'
  trends.forEach(t => {
    const c = t.count || t.value || 0
    if (c > max) {
      max = c
      peak = t.year || t.name
    }
  })
  return peak
})

const keywordCount = computed(() => {
  return (store.keywordData || []).length
})

const dataScopeText = computed(() => {
  const parts = []
  if (filters.discipline) {
    const d = allDisciplines.find(a => a.value === filters.discipline)
    parts.push(d ? d.label : filters.discipline)
  } else {
    parts.push('全部学科')
  }
  if (filters.year_from || filters.year_to) {
    const from = filters.year_from || '起始'
    const to = filters.year_to || '至今'
    parts.push(`${from} - ${to}`)
  } else {
    parts.push('全部年份')
  }
  if (filters.importance_min) {
    parts.push(`>= ${filters.importance_min} 星`)
  } else {
    parts.push('全部重要程度')
  }
  return parts.join(' / ')
})

// Render charts
function renderPieChart() {
  if (!pieRef.value) return
  if (!pieChart) pieChart = echarts.init(pieRef.value)

  const data = (store.disciplineData || []).map(d => ({
    name: d.name || d.discipline || '其他',
    value: d.value || d.count || 0,
  }))

  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} 篇 ({d}%)' },
    series: [
      {
        type: 'pie',
        radius: ['45%', '72%'],
        center: ['50%', '50%'],
        roseType: 'radius',
        itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
        label: { show: true, fontSize: 11, formatter: '{b}\n{d}%' },
        emphasis: {
          label: { fontSize: 16, fontWeight: 'bold' },
          itemStyle: { shadowBlur: 12, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.2)' },
        },
        data,
        color: Object.values(disciplineColorMap),
      },
    ],
  })
}

function renderBarChart() {
  if (!barRef.value) return
  if (!barChart) barChart = echarts.init(barRef.value)

  const trends = store.yearTrendData || []
  const years = trends.map(t => t.year || t.name)
  const counts = trends.map(t => t.count || t.value || 0)

  barChart.setOption({
    tooltip: { trigger: 'axis', formatter: '{b}年: {c} 篇' },
    xAxis: {
      type: 'category',
      data: years,
      axisLabel: { rotate: 45, fontSize: 10 },
      axisTick: { alignWithLabel: true },
    },
    yAxis: { type: 'value', name: '论文数' },
    grid: { left: 50, right: 20, top: 20, bottom: 55 },
    series: [
      {
        type: 'bar',
        data: counts,
        barWidth: '60%',
        itemStyle: {
          borderRadius: [4, 4, 0, 0],
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#5b8c5a' },
            { offset: 1, color: '#3d6b4f' },
          ]),
        },
        emphasis: {
          itemStyle: { color: '#3d6b4f' },
        },
      },
    ],
  })
}

function renderCloudChart() {
  if (!cloudRef.value) return
  if (!cloudChart) cloudChart = echarts.init(cloudRef.value)

  const data = store.keywordData || []
  if (!data.length) {
    cloudChart.setOption({ title: { text: '暂无关键词数据', left: 'center', top: 'center', textStyle: { color: '#999', fontSize: 14 } } })
    return
  }

  const maxVal = Math.max(...data.map(d => d.value || d.count || 1), 1)

  cloudChart.setOption({
    tooltip: { show: true, formatter: (p) => `${p.name}: ${p.value}` },
    series: [
      {
        type: 'wordCloud',
        shape: 'circle',
        sizeRange: [14, 52],
        rotationRange: [-30, 30],
        rotationStep: 15,
        gridSize: 10,
        drawOutOfBound: false,
        layoutAnimation: true,
        textStyle: {
          fontFamily: '"PingFang SC", "Microsoft YaHei", sans-serif',
          fontWeight: 'bold',
          color: () => {
            const colors = ['#3d6b4f', '#5b8c5a', '#8ab88a', '#1e88e5', '#43a047', '#8e24aa', '#e53935', '#fb8c00', '#3949ab', '#00897b']
            return colors[Math.floor(Math.random() * colors.length)]
          },
        },
        data: data.map(d => ({
          name: d.name || d.keyword || '',
          value: d.value || d.count || 1,
        })),
        emphasis: {
          focus: 'self',
          textStyle: { shadowBlur: 8, shadowColor: 'rgba(0,0,0,0.3)' },
        },
      },
    ],
  }, true)
}

function disposeAllCharts() {
  pieChart?.dispose()
  barChart?.dispose()
  cloudChart?.dispose()
  pieChart = null
  barChart = null
  cloudChart = null
}

function renderAllCharts() {
  disposeAllCharts()
  nextTick(() => {
    renderPieChart()
    renderBarChart()
    renderCloudChart()
  })
}

function applyFilters() {
  store.fetchAll({
    discipline: filters.discipline || undefined,
    year_from: filters.year_from,
    year_to: filters.year_to,
    importance_min: filters.importance_min,
  })
}

function clearFilters() {
  filters.discipline = ''
  filters.year_from = null
  filters.year_to = null
  filters.importance_min = null
  applyFilters()
}

// Render charts after data loads
watch(
  () => store.loading,
  (val) => {
    if (!val) {
      renderAllCharts()
    }
  }
)

onMounted(async () => {
  await store.fetchAll()
  renderAllCharts()
})

onUnmounted(() => {
  disposeAllCharts()
})

window.addEventListener('resize', () => {
  pieChart?.resize()
  barChart?.resize()
  cloudChart?.resize()
})
</script>

<style scoped>
.stats-page {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text);
  margin-bottom: 4px;
}

.page-desc {
  font-size: 13px;
  color: var(--text-muted);
  margin-bottom: 16px;
}

/* Filter Bar */
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px 20px;
  margin-bottom: 16px;
  padding: 12px 16px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
}

.filter-row {
  display: flex;
  align-items: center;
  gap: 6px;
}

.filter-label {
  font-size: 13px;
  color: var(--text-muted);
  white-space: nowrap;
}

.filter-sep {
  color: var(--text-muted);
}

.year-input {
  width: 105px;
}

.importance-select {
  width: 120px;
}

.clear-btn {
  font-size: 13px;
  color: var(--text-muted);
}

/* Stat Cards */
.stat-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 18px 20px;
}

.sc-icon {
  width: 46px;
  height: 46px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.sc-info {
  display: flex;
  flex-direction: column;
}

.sc-num {
  font-size: 24px;
  font-weight: 700;
  color: var(--text);
  line-height: 1;
}

.sc-label {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

/* Charts Row */
.charts-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}

.charts-row.full-width {
  grid-template-columns: 1fr;
}

.chart-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px;
}

.chart-card-header {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 8px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border);
}

.chart-box {
  width: 100%;
  height: 320px;
}

.cloud-box {
  height: 380px;
}

/* Data Scope */
.data-scope {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: var(--tag-bg);
  border-radius: 8px;
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 4px;
  margin-bottom: 24px;
}

.data-scope strong {
  color: var(--text);
}

@media (max-width: 800px) {
  .stat-cards {
    grid-template-columns: repeat(2, 1fr);
  }
  .charts-row {
    grid-template-columns: 1fr;
  }
}
</style>
