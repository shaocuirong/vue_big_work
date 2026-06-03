<template>
  <div class="paper-square">
    <!-- Search Bar -->
    <SearchBar v-model="filters.search" placeholder="搜索论文标题或摘要..." class="search-input" />

    <!-- Filter Bar -->
    <div class="filter-bar">
      <div class="filter-row">
        <span class="filter-label">学科</span>
        <div class="discipline-chips">
          <el-tag
            v-for="d in activeDisciplines"
            :key="d"
            closable
            :color="disciplineColorMap[d]"
            effect="dark"
            size="small"
            @close="removeDiscipline(d)"
          >
            {{ d }}
          </el-tag>
          <el-popover placement="bottom-start" :width="240" trigger="click">
            <template #reference>
              <el-tag size="small" class="add-tag" @click.stop>
                + 添加
              </el-tag>
            </template>
            <div class="discipline-options">
              <el-checkbox-group v-model="activeDisciplines">
                <div v-for="d in allDisciplines" :key="d" class="discipline-option">
                  <el-checkbox :label="d" :value="d">{{ d }}</el-checkbox>
                </div>
              </el-checkbox-group>
            </div>
          </el-popover>
        </div>
      </div>

      <div class="filter-row">
        <span class="filter-label">年份</span>
        <el-input-number v-model="filters.year_from" :min="1900" :max="2026" placeholder="起始" size="small" controls-position="right" class="year-input" />
        <span class="filter-sep">—</span>
        <el-input-number v-model="filters.year_to" :min="1900" :max="2026" placeholder="结束" size="small" controls-position="right" class="year-input" />
      </div>

      <div class="filter-row">
        <span class="filter-label">重要程度</span>
        <el-select v-model="filters.importance_min" placeholder="不限" size="small" class="importance-select">
          <el-option label="不限" :value="null" />
          <el-option label="≥ ★" :value="1" />
          <el-option label="≥ ★★" :value="2" />
          <el-option label="≥ ★★★" :value="3" />
          <el-option label="≥ ★★★★" :value="4" />
          <el-option label="★★★★★" :value="5" />
        </el-select>
      </div>

      <div class="filter-row">
        <span class="filter-label">排序</span>
        <el-select v-model="filters.sortBy" size="small" class="sort-select">
          <el-option label="最新发布" value="created_at" />
          <el-option label="重要程度" value="importance" />
          <el-option label="发表年份" value="year" />
        </el-select>
        <el-radio-group v-model="filters.sortOrder" size="small">
          <el-radio-button value="desc">降序</el-radio-button>
          <el-radio-button value="asc">升序</el-radio-button>
        </el-radio-group>
      </div>

      <div class="filter-row">
        <el-link type="default" :underline="false" class="clear-btn" @click="clearAllFilters">清除全部筛选</el-link>
      </div>
    </div>

    <!-- Summary Line -->
    <div class="summary-line" v-if="!paperStore.loading">
      当前筛选: {{ summaryText }}
    </div>

    <!-- Content -->
    <LoadingSpinner v-if="paperStore.loading" />
    <ErrorDisplay v-else-if="paperStore.error" :message="paperStore.error" @retry="applyFilters" />
    <EmptyState v-else-if="paperStore.papers.length === 0" text="没有找到匹配的论文" />
    <template v-else>
      <div class="card-grid">
        <div v-for="paper in paperStore.papers" :key="paper.id" class="card-item">
          <PaperCard :paper="paper" @click="goDetail" />
        </div>
      </div>
      <div class="pagination-wrap" v-if="paperStore.total > paperStore.pageSize">
        <el-pagination
          :current-page="paperStore.page"
          :page-size="paperStore.pageSize"
          :total="paperStore.total"
          layout="prev, pager, next"
          @current-change="onPageChange"
        />
      </div>
    </template>
  </div>
</template>

<script setup>
import { reactive, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { usePaperStore } from '@/stores/paper'
import SearchBar from '@/components/paper/SearchBar.vue'
import PaperCard from '@/components/paper/PaperCard.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import ErrorDisplay from '@/components/common/ErrorDisplay.vue'

const router = useRouter()
const paperStore = usePaperStore()

const allDisciplines = [
  'Mathematics', 'Physics', 'Computer Science',
  'Biology', 'Chemistry', 'Humanities', 'Engineering',
]

const disciplineColorMap = {
  'Computer Science': '#43a047',
  'Physics': '#1e88e5',
  'Biology': '#e53935',
  'Chemistry': '#fb8c00',
  'Mathematics': '#8e24aa',
  'Humanities': '#3949ab',
  'Engineering': '#00897b',
}

const activeDisciplines = computed({
  get: () => paperStore.selectedDisciplines,
  set: (val) => {
    paperStore.setSelectedDisciplines(val)
    applyFilters()
  },
})

const filters = reactive({
  search: '',
  year_from: null,
  year_to: null,
  importance_min: null,
  sortBy: 'created_at',
  sortOrder: 'desc',
})

const summaryText = computed(() => {
  const parts = []
  if (activeDisciplines.value.length > 0) {
    parts.push(activeDisciplines.value.join(' + '))
  } else {
    parts.push('全部学科')
  }
  if (filters.year_from || filters.year_to) {
    const from = filters.year_from || '起始'
    const to = filters.year_to || '至今'
    parts.push(`${from}-${to}`)
  }
  if (filters.importance_min) {
    const stars = '★'.repeat(filters.importance_min)
    parts.push(`≥ ${stars}`)
  }
  parts.push(`${paperStore.total} 篇`)
  return parts.join(' · ')
})

function applyFilters() {
  paperStore.setFilters({
    search: filters.search,
    year_from: filters.year_from,
    year_to: filters.year_to,
    importance_min: filters.importance_min,
    sortBy: filters.sortBy,
    sortOrder: filters.sortOrder,
  })
  paperStore.fetchPapers()
}

function removeDiscipline(d) {
  activeDisciplines.value = activeDisciplines.value.filter(item => item !== d)
}

function clearAllFilters() {
  filters.year_from = null
  filters.year_to = null
  filters.importance_min = null
  filters.sortBy = 'created_at'
  filters.sortOrder = 'desc'
  activeDisciplines.value = []
  paperStore.setSelectedDisciplines([])
  applyFilters()
}

function goDetail(paper) {
  router.push(`/papers/${paper.id}`)
}

function onPageChange(page) {
  paperStore.setPage(page)
  paperStore.fetchPapers()
}

// Debounced search
let searchTimer = null
watch(() => filters.search, () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    applyFilters()
  }, 400)
})

watch([() => filters.sortBy, () => filters.sortOrder, () => filters.year_from, () => filters.year_to, () => filters.importance_min], () => {
  applyFilters()
})

onMounted(() => {
  applyFilters()
})
</script>

<style scoped>
.paper-square {
  max-width: 1200px;
  margin: 0 auto;
}

.search-input {
  margin-bottom: 16px;
}

/* Filter Bar */
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px 20px;
  margin-bottom: 12px;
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

.discipline-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
}

.add-tag {
  border: 1px dashed var(--border);
  background: transparent;
  color: var(--text-muted);
  cursor: pointer;
}

.discipline-options {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.discipline-option {
  padding: 2px 0;
}

.year-input {
  width: 110px;
}

.filter-sep {
  color: var(--text-muted);
}

.importance-select,
.sort-select {
  width: 120px;
}

.clear-btn {
  font-size: 13px;
  color: var(--text-muted);
}

/* Summary */
.summary-line {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 16px;
  padding: 8px 12px;
  background: var(--tag-bg);
  border-radius: 6px;
}

/* Card Grid - CSS columns waterfall */
.card-grid {
  column-count: 3;
  column-gap: 16px;
}

.card-item {
  break-inside: avoid;
  margin-bottom: 16px;
}

@media (max-width: 1024px) {
  .card-grid {
    column-count: 2;
  }
}

@media (max-width: 640px) {
  .card-grid {
    column-count: 1;
  }
}

/* Pagination */
.pagination-wrap {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}
</style>
