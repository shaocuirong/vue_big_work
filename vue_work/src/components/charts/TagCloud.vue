<template>
  <div ref="chartRef" class="chart-box"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import 'echarts-wordcloud'

const props = defineProps({ data: Array })
const chartRef = ref(null)
let chart = null

function render() {
  if (!chartRef.value || !props.data.length) return
  if (!chart) chart = echarts.init(chartRef.value)

  const maxVal = Math.max(...props.data.map(d => d.value), 1)
  chart.setOption({
    tooltip: {},
    series: [{
      type: 'wordCloud',
      shape: 'circle',
      sizeRange: [12, 48],
      rotationRange: [-30, 30],
      gridSize: 8,
      drawOutOfBound: false,
      textStyle: {
        fontFamily: 'sans-serif',
        fontWeight: 'bold',
        color: () => '#' + Math.floor(Math.random() * 16777215).toString(16).padStart(6, '0'),
      },
      data: props.data.map(d => ({
        name: d.name,
        value: d.value,
        textStyle: {
          fontSize: 12 + (d.value / maxVal) * 36,
        },
      })),
    }],
  })
}

watch(() => props.data, render, { deep: true })
onMounted(render)
onUnmounted(() => chart?.dispose())
</script>

<style scoped>
.chart-box { width: 100%; height: 350px; }
</style>
