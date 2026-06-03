<template>
  <div ref="chartRef" class="graph-container"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({ data: Object })
const chartRef = ref(null)
let chart = null

const colorPalette = [
  '#409eff', '#67c23a', '#e6a23c', '#f56c6c',
  '#909399', '#764ba2', '#36cfc9', '#ff8c42',
]

function initChart() {
  if (!chartRef.value) return
  chart = echarts.init(chartRef.value)

  const categories = [...new Set(props.data.nodes.map(n => n.discipline))]
  const categoryMap = {}
  categories.forEach((c, i) => { categoryMap[c] = i })

  const option = {
    tooltip: {
      formatter: (params) => {
        if (params.dataType === 'node') {
          return `<strong>${params.name}</strong><br/>${params.data.description || ''}`
        }
        return `${params.data.source} → ${params.data.target}`
      },
    },
    legend: { data: categories.map(c => ({ name: c })), bottom: 0 },
    series: [{
      type: 'graph',
      layout: 'force',
      roam: true,
      draggable: true,
      force: { repulsion: 300, edgeLength: [100, 250], gravity: 0.1 },
      categories: categories.map((c, i) => ({ name: c, itemStyle: { color: colorPalette[i % colorPalette.length] } })),
      data: props.data.nodes.map(n => ({
        id: n.id,
        name: n.name,
        symbolSize: n.symbolSize || 20,
        description: n.description,
        category: categoryMap[n.discipline] || 0,
      })),
      links: props.data.links.map(l => ({
        source: l.source,
        target: l.target,
        label: { show: true, formatter: l.relation_type || '' },
      })),
      label: { show: true, fontSize: 11 },
      emphasis: { focus: 'adjacency', label: { fontSize: 14 } },
    }],
  }

  chart.setOption(option)

  chart.on('click', (params) => {
    if (params.dataType === 'node' && params.data.description) {
      chart.setOption({
        tooltip: {
          ...option.tooltip,
          alwaysShowContent: true,
          triggerOn: 'none',
        },
      })
    }
  })
}

watch(() => props.data, () => {
  if (chart) {
    chart.dispose()
    chart = null
  }
  initChart()
}, { deep: true })

onMounted(() => initChart())
onUnmounted(() => {
  if (chart) {
    chart.dispose()
    chart = null
  }
})

window.addEventListener('resize', () => chart?.resize())
</script>

<style scoped>
.graph-container {
  width: 100%;
  height: 500px;
  border-radius: 8px;
  background: #fff;
  margin-top: 8px;
}
</style>
