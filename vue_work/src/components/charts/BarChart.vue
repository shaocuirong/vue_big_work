<template>
  <div ref="chartRef" class="chart-box"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({ data: Array })
const chartRef = ref(null)
let chart = null

function render() {
  if (!chartRef.value) return
  if (!chart) chart = echarts.init(chartRef.value)

  const years = props.data.map(d => d.year)
  const counts = props.data.map(d => d.count)

  chart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { data: years, axisLabel: { rotate: 45 } },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar',
      data: counts,
      itemStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: '#409eff' },
          { offset: 1, color: '#764ba2' },
        ]),
      },
      barWidth: '60%',
    }],
    grid: { left: 40, right: 20, top: 20, bottom: 50 },
  })
}

watch(() => props.data, render, { deep: true })
onMounted(render)
onUnmounted(() => chart?.dispose())
</script>

<style scoped>
.chart-box { width: 100%; height: 350px; }
</style>
