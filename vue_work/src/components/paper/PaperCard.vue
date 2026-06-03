<template>
  <el-card class="paper-card" shadow="hover" @click="$emit('click', paper)">
    <template #header>
      <div class="card-header">
        <el-tag :type="disciplineColor" size="small">{{ paper.discipline }}</el-tag>
        <el-rate :model-value="paper.importance" disabled size="small" show-score text-color="#ff9900" />
      </div>
    </template>
    <h4 class="card-title">{{ paper.title }}</h4>
    <p class="card-authors">{{ paper.authors }}</p>
    <p class="card-abstract">{{ truncatedAbstract }}</p>
    <div class="card-footer">
      <span>{{ paper.year }}</span>
      <el-tag v-for="tag in tags" :key="tag" size="small" type="info" class="kw-tag">{{ tag }}</el-tag>
    </div>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({ paper: Object })
defineEmits(['click'])

const colors = {
  'Computer Science': '',
  'Physics': 'success',
  'Biology': 'success',
  'Chemistry': 'warning',
  'Mathematics': 'warning',
  'Humanities': 'info',
  'Engineering': '',
}
const disciplineColor = computed(() => colors[props.paper.discipline] || '')

const tags = computed(() => {
  if (!props.paper.keywords) return []
  return props.paper.keywords.split(',').slice(0, 3).map(k => k.trim())
})

const truncatedAbstract = computed(() => {
  const abs = props.paper.abstract || ''
  return abs.length > 120 ? abs.slice(0, 120) + '...' : abs
})
</script>

<style scoped>
.paper-card {
  cursor: pointer;
  height: 100%;
  transition: transform 0.2s;
}
.paper-card:hover {
  transform: translateY(-2px);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.card-title {
  font-size: 15px;
  margin-bottom: 6px;
}
.card-authors {
  font-size: 12px;
  color: #999;
  margin-bottom: 6px;
}
.card-abstract {
  font-size: 13px;
  color: #666;
  line-height: 1.5;
  margin-bottom: 8px;
}
.card-footer {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #999;
}
.kw-tag {
  font-size: 11px;
}
</style>
