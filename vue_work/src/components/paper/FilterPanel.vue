<template>
  <div class="filter-panel">
    <el-select v-model="discipline" placeholder="学科筛选" clearable @change="onChange">
      <el-option v-for="d in disciplines" :key="d" :label="d" :value="d" />
    </el-select>
    <el-select v-model="sortBy" @change="onChange">
      <el-option label="最新发布" value="created_at" />
      <el-option label="重要程度" value="importance" />
      <el-option label="发表年份" value="year" />
    </el-select>
    <el-radio-group v-model="sortOrder" @change="onChange">
      <el-radio-button value="desc">降序</el-radio-button>
      <el-radio-button value="asc">升序</el-radio-button>
    </el-radio-group>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const disciplines = [
  'Mathematics', 'Physics', 'Computer Science',
  'Biology', 'Chemistry', 'Humanities', 'Engineering',
]

const emit = defineEmits(['change'])
const discipline = ref('')
const sortBy = ref('created_at')
const sortOrder = ref('desc')

function onChange() {
  emit('change', {
    discipline: discipline.value,
    sort_by: sortBy.value,
    sort_order: sortOrder.value,
  })
}
</script>

<style scoped>
.filter-panel {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
</style>
