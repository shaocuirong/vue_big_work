<template>
  <div class="paper-square">
    <h2>论文广场</h2>
    <SearchBar v-model="filters.search" />
    <FilterPanel @change="onFilterChange" style="margin-top: 12px;" />

    <LoadingSpinner v-if="paperStore.loading" />
    <ErrorDisplay v-else-if="paperStore.error" :message="paperStore.error" @retry="paperStore.fetchPapers()" />
    <EmptyState v-else-if="paperStore.papers.length === 0" text="没有找到匹配的论文" />
    <template v-else>
      <el-row :gutter="16">
        <el-col v-for="paper in paperStore.papers" :key="paper.id" :xs="24" :sm="12" :md="8" :lg="6" style="margin-bottom: 16px">
          <PaperCard :paper="paper" @click="goDetail" />
        </el-col>
      </el-row>
      <el-pagination
        v-if="paperStore.total > paperStore.pageSize"
        :current-page="paperStore.page"
        :page-size="paperStore.pageSize"
        :total="paperStore.total"
        layout="prev, pager, next"
        @current-change="onPageChange"
        style="justify-content: center; margin-top: 20px;"
      />
    </template>
  </div>
</template>

<script setup>
import { reactive, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { usePaperStore } from '@/stores/paper'
import SearchBar from '@/components/paper/SearchBar.vue'
import FilterPanel from '@/components/paper/FilterPanel.vue'
import PaperCard from '@/components/paper/PaperCard.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import ErrorDisplay from '@/components/common/ErrorDisplay.vue'

const router = useRouter()
const paperStore = usePaperStore()
const filters = reactive({ search: '' })

onMounted(() => paperStore.fetchPapers())

function onFilterChange(f) {
  paperStore.setFilters({ ...f, search: filters.search })
  paperStore.fetchPapers()
}
function onPageChange(page) {
  paperStore.setPage(page)
  paperStore.fetchPapers()
}
function goDetail(paper) {
  router.push(`/papers/${paper.id}`)
}

watch(() => filters.search, () => {
  paperStore.setFilters({ ...paperStore.filters, search: filters.search })
  paperStore.fetchPapers()
})
</script>


<style scoped>
.paper-square h2 {
  margin-bottom: 16px;
}
</style>
