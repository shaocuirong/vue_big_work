<template>
  <div class="knowledge-base">
    <h2>学科基础知识</h2>
    <el-tabs v-model="activeTab" @tab-change="onTabChange">
      <el-tab-pane v-for="d in disciplines" :key="d.value" :label="d.label" :name="d.value" />
    </el-tabs>

    <LoadingSpinner v-if="store.loading" />
    <ErrorDisplay v-else-if="store.error" :message="store.error" @retry="store.fetchGraph(activeTab)" />
    <EmptyState v-else-if="!store.graphData.nodes.length" text="暂无知识图谱数据" />
    <KnowledgeGraph v-else :data="store.graphData" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useKnowledgeStore } from '@/stores/knowledge'
import KnowledgeGraph from '@/components/knowledge/KnowledgeGraph.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import ErrorDisplay from '@/components/common/ErrorDisplay.vue'

const store = useKnowledgeStore()
const activeTab = ref(store.selectedDiscipline)
const disciplines = ref([])

onMounted(async () => {
  await store.fetchDisciplines()
  disciplines.value = store.disciplines || []
  if (!disciplines.value.length) {
    disciplines.value = [
      'Mathematics', 'Physics', 'Computer Science',
      'Biology', 'Chemistry', 'Humanities', 'Engineering',
    ].map(d => ({ value: d, label: d }))
  }
  await store.fetchGraph(activeTab.value)
})

function onTabChange(name) {
  store.fetchGraph(name)
}
</script>

<style scoped>
.knowledge-base h2 { margin-bottom: 16px; }
</style>
