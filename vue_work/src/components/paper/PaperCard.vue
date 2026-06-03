<template>
  <div class="paper-card" @click="$emit('click', paper)">
    <div class="card-top">
      <span class="discipline-tag" :style="disciplineStyle">{{ paper.discipline }}</span>
      <el-rate :model-value="paper.importance" disabled size="small" show-score text-color="#ff9900" />
    </div>
    <h4 class="card-title">{{ paper.title }}</h4>
    <p class="card-authors">{{ paper.authors }}<span class="card-year"> &middot; {{ paper.year }}</span></p>
    <p class="card-abstract">{{ truncatedAbstract }}</p>
    <div class="card-keywords">
      <span v-for="tag in tags" :key="tag" class="kw-pill">{{ tag }}</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({ paper: Object })
defineEmits(['click'])

const disciplineColors = {
  'Computer Science': { bg: '#e8f5e9', color: '#2e7d32', border: '#a5d6a7' },
  'Physics': { bg: '#e3f2fd', color: '#1565c0', border: '#90caf9' },
  'Biology': { bg: '#fce4ec', color: '#c62828', border: '#ef9a9a' },
  'Chemistry': { bg: '#fff3e0', color: '#e65100', border: '#ffcc80' },
  'Mathematics': { bg: '#f3e5f5', color: '#6a1b9a', border: '#ce93d8' },
  'Humanities': { bg: '#e8eaf6', color: '#283593', border: '#9fa8da' },
  'Engineering': { bg: '#e0f2f1', color: '#00695c', border: '#80cbc4' },
}

const disciplineStyle = computed(() => {
  const c = disciplineColors[props.paper.discipline]
  if (c) {
    return {
      background: c.bg,
      color: c.color,
      borderColor: c.border,
    }
  }
  return {
    background: 'var(--tag-bg)',
    color: 'var(--text-secondary)',
    borderColor: 'var(--border)',
  }
})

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
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px;
  height: 100%;
  transition: transform 0.2s, box-shadow 0.2s;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.paper-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
}

.card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.discipline-tag {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 4px;
  border: 1px solid;
}

.card-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text);
  line-height: 1.4;
}

.card-authors {
  font-size: 12px;
  color: var(--text-muted);
}

.card-year {
  color: var(--text-muted);
}

.card-abstract {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.55;
  flex: 1;
}

.card-keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.kw-pill {
  font-size: 11px;
  color: var(--text-secondary);
  background: var(--tag-bg);
  padding: 2px 8px;
  border-radius: 10px;
}
</style>
