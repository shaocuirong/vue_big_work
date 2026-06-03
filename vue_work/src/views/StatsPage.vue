<template>
  <div class="stats-page">
    <h2>学科分布统计</h2>
    <LoadingSpinner v-if="store.loading" />
    <ErrorDisplay v-else-if="store.error" :message="store.error" @retry="store.fetchAll()" />
    <template v-else>
      <el-row :gutter="16">
        <el-col :xs="24" :md="12" style="margin-bottom: 16px;">
          <el-card><template #header>学科论文分布</template><PieChart :data="store.disciplineData" /></el-card>
        </el-col>
        <el-col :xs="24" :md="12" style="margin-bottom: 16px;">
          <el-card><template #header>年度趋势</template><BarChart :data="store.yearTrendData" /></el-card>
        </el-col>
      </el-row>
      <el-row>
        <el-col :span="24" style="margin-bottom: 16px;">
          <el-card><template #header>热门关键词</template><TagCloud :data="store.keywordData" /></el-card>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useStatsStore } from '@/stores/stats'
import PieChart from '@/components/charts/PieChart.vue'
import BarChart from '@/components/charts/BarChart.vue'
import TagCloud from '@/components/charts/TagCloud.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import ErrorDisplay from '@/components/common/ErrorDisplay.vue'

const store = useStatsStore()
onMounted(() => store.fetchAll())
</script>

<style scoped>
.stats-page h2 { margin-bottom: 16px; }
</style>
