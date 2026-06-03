<template>
  <div class="knowledge-base">
    <h2 class="page-title">学科基础知识</h2>
    <p class="page-desc">点击学科标签查看知识图谱，点击节点查看详细描述</p>

    <!-- Horizontal Tab Bar -->
    <div class="discipline-tabs">
      <button
        v-for="d in disciplines"
        :key="d.value"
        class="tab-btn"
        :class="{ active: activeTab === d.value }"
        :style="activeTab === d.value ? { borderColor: d.color, color: d.color } : {}"
        @click="onTabChange(d.value)"
      >
        <span class="tab-dot" :style="{ background: d.color }"></span>
        {{ d.label }}
      </button>
    </div>

    <!-- Loading / Error / Empty states -->
    <LoadingSpinner v-if="store.loading" />
    <ErrorDisplay v-else-if="store.error" :message="store.error" @retry="store.fetchGraph(activeTab)" />
    <div v-else-if="!graphNodes.length" class="empty-wrap">
      <el-empty description="暂无知识图谱数据" />
    </div>

    <!-- Main content area: Graph + Floating Card -->
    <div v-else class="graph-content">
      <div class="graph-main">
        <div ref="chartRef" class="echarts-graph"></div>
        <!-- Floating detail card -->
        <transition name="fade">
          <div
            v-if="floatingCard.visible"
            class="floating-card"
            :style="{ left: floatingCard.x + 'px', top: floatingCard.y + 'px' }"
          >
            <div class="fc-header">
              <h4>{{ floatingCard.name }}</h4>
              <el-tag size="small" :style="getDisciplineTagStyle(floatingCard.discipline)">
                {{ floatingCard.discipline }}
              </el-tag>
            </div>
            <p class="fc-desc">{{ floatingCard.description || '暂无详细描述' }}</p>
            <button class="fc-close" @click="floatingCard.visible = false">&times;</button>
          </div>
        </transition>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useKnowledgeStore } from '@/stores/knowledge'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import ErrorDisplay from '@/components/common/ErrorDisplay.vue'
import * as echarts from 'echarts'

const store = useKnowledgeStore()
const activeTab = ref('Computer Science')
const chartRef = ref(null)
let chart = null

const disciplines = [
  { value: 'Computer Science', label: '计算机科学', color: '#43a047' },
  { value: 'Physics', label: '物理学', color: '#1e88e5' },
  { value: 'Mathematics', label: '数学', color: '#8e24aa' },
  { value: 'Biology', label: '生物学', color: '#e53935' },
  { value: 'Chemistry', label: '化学', color: '#fb8c00' },
  { value: 'Humanities', label: '人文学科', color: '#3949ab' },
  { value: 'Engineering', label: '工程学', color: '#00897b' },
]

const disciplineTagStyles = {
  'Computer Science': { background: '#e8f5e9', borderColor: '#a5d6a7', color: '#2e7d32' },
  'Physics': { background: '#e3f2fd', borderColor: '#90caf9', color: '#1565c0' },
  'Mathematics': { background: '#f3e5f5', borderColor: '#ce93d8', color: '#6a1b9a' },
  'Biology': { background: '#fce4ec', borderColor: '#ef9a9a', color: '#c62828' },
  'Chemistry': { background: '#fff3e0', borderColor: '#ffcc80', color: '#e65100' },
  'Humanities': { background: '#e8eaf6', borderColor: '#9fa8da', color: '#283593' },
  'Engineering': { background: '#e0f2f1', borderColor: '#80cbc4', color: '#00695c' },
}

const disciplineColorMap = {
  'Computer Science': '#43a047',
  'Physics': '#1e88e5',
  'Mathematics': '#8e24aa',
  'Biology': '#e53935',
  'Chemistry': '#fb8c00',
  'Humanities': '#3949ab',
  'Engineering': '#00897b',
}

function getDisciplineTagStyle(disc) {
  return disciplineTagStyles[disc] || {}
}

const graphNodes = computed(() => store.graphData?.nodes || [])
const graphLinks = computed(() => store.graphData?.links || [])

// Floating card
const floatingCard = ref({
  visible: false,
  name: '',
  description: '',
  discipline: '',
  x: 0,
  y: 0,
})

function initChart() {
  if (!chartRef.value) return
  if (chart) {
    chart.dispose()
    chart = null
  }
  chart = echarts.init(chartRef.value)

  const categories = [...new Set(graphNodes.value.map(n => n.discipline || 'Other'))]
  const catColors = categories.map(c => disciplineColorMap[c] || '#8c7a5a')

  const option = {
    tooltip: {
      show: false,
    },
    legend: {
      data: categories.map(c => ({ name: c })),
      bottom: 8,
      textStyle: { fontSize: 12, color: '#6b5f4a' },
    },
    series: [
      {
        type: 'graph',
        layout: 'force',
        roam: true,
        draggable: true,
        force: {
          repulsion: 400,
          edgeLength: [80, 200],
          gravity: 0.08,
          friction: 0.6,
        },
        categories: categories.map((c, i) => ({
          name: c,
          itemStyle: { color: catColors[i] || '#3d6b4f' },
        })),
        data: graphNodes.value.map((n, i) => ({
          id: n.id || i,
          name: n.name,
          symbolSize: n.symbolSize || 18 + Math.random() * 14,
          category: categories.indexOf(n.discipline || 'Other'),
          description: n.description,
          discipline: n.discipline,
        })),
        links: graphLinks.value.map(l => ({
          source: l.source,
          target: l.target,
          lineStyle: {
            color: '#d5cfc0',
            curveness: 0.1,
            opacity: 0.6,
          },
        })),
        label: {
          show: true,
          fontSize: 11,
          color: '#2c2416',
          formatter: (p) => p.name,
        },
        emphasis: {
          focus: 'adjacency',
          label: { fontSize: 14, fontWeight: 'bold' },
          itemStyle: { shadowBlur: 12, shadowColor: 'rgba(61, 107, 79, 0.3)' },
        },
        lineStyle: {
          color: '#d5cfc0',
          opacity: 0.5,
        },
      },
    ],
  }

  chart.setOption(option)

  // Click handler
  chart.on('click', (params) => {
    if (params.dataType === 'node') {
      floatingCard.value = {
        visible: true,
        name: params.data.name,
        description: params.data.description || '',
        discipline: params.data.discipline || '',
        x: Math.min(params.event.event.clientX - 360, 500),
        y: Math.min(params.event.event.clientY - 100, 400),
      }
    } else {
      floatingCard.value.visible = false
    }
  })

  chart.getZr().on('click', () => {
    floatingCard.value.visible = false
  })
}

function onTabChange(value) {
  activeTab.value = value
  store.fetchGraph(value)
}

watch(
  () => store.graphData,
  () => {
    if (store.graphData?.nodes?.length) {
      nextTick(initChart)
    }
  },
  { deep: true }
)

onMounted(async () => {
  await store.fetchGraph(activeTab.value)
  if (graphNodes.value.length) {
    nextTick(initChart)
  }
})

onUnmounted(() => {
  if (chart) {
    chart.dispose()
    chart = null
  }
})

window.addEventListener('resize', () => chart?.resize())
</script>

<style scoped>
.knowledge-base {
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

/* Discipline Tabs */
.discipline-tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 7px 16px;
  border: 2px solid var(--border);
  border-radius: 20px;
  background: var(--surface);
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.tab-btn:hover {
  border-color: var(--accent-light);
  color: var(--accent);
  background: var(--tag-bg);
}

.tab-btn.active {
  background: var(--tag-bg);
  font-weight: 600;
}

.tab-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}

.empty-wrap {
  padding: 40px 0;
}

/* Graph Content */
.graph-content {
  position: relative;
}

.graph-main {
  position: relative;
  width: 100%;
  height: 540px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  overflow: hidden;
}

.echarts-graph {
  width: 100%;
  height: 100%;
}

/* Floating Card */
.floating-card {
  position: absolute;
  background: var(--surface);
  border: 2px solid var(--accent-light);
  border-radius: 10px;
  padding: 16px;
  max-width: 300px;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.12);
  z-index: 20;
}

.fc-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}

.fc-header h4 {
  font-size: 15px;
  font-weight: 600;
  color: var(--text);
  line-height: 1.3;
}

.fc-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.65;
}

.fc-close {
  position: absolute;
  top: 6px;
  right: 10px;
  background: none;
  border: none;
  font-size: 18px;
  color: var(--text-muted);
  cursor: pointer;
  padding: 0;
  line-height: 1;
}

.fc-close:hover {
  color: var(--text);
}

/* Transition */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
