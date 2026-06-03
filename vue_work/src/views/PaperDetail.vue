<template>
  <div class="paper-detail" v-loading="paperStore.loading">
    <!-- Top Bar -->
    <div class="top-bar">
      <el-button text :icon="'ArrowLeft'" @click="$router.back()">
        返回
      </el-button>
      <div class="top-bar-actions">
        <el-button
          :type="isBookmarked ? 'warning' : 'default'"
          size="small"
          @click="toggleBookmark"
        >
          {{ isBookmarked ? '已收藏' : '收藏' }}
        </el-button>
        <el-button size="small" @click="$router.push(`/papers/${paper?.id}/edit`)">
          编辑
        </el-button>
        <el-button size="small" type="danger" @click="handleDelete">
          删除
        </el-button>
      </div>
    </div>

    <template v-if="paper">
      <article class="reading-content">
        <!-- Meta Row -->
        <div class="meta-row">
          <el-tag :style="disciplineStyle" size="small">{{ paper.discipline }}</el-tag>
          <el-rate :model-value="paper.importance" disabled show-score text-color="#ff9900" />
          <span class="year-badge">{{ paper.year }}</span>
        </div>

        <!-- Title -->
        <h1 class="paper-title">{{ paper.title }}</h1>

        <!-- Authors -->
        <p class="paper-authors">{{ paper.authors }}</p>

        <!-- Keywords -->
        <div v-if="paper.keywords" class="paper-keywords">
          <span v-for="kw in keywordList" :key="kw" class="kw-pill">{{ kw.trim() }}</span>
        </div>

        <el-divider />

        <!-- Abstract -->
        <section class="paper-section">
          <h3 class="section-heading">摘要</h3>
          <p class="abstract-text">{{ paper.abstract || '暂无摘要' }}</p>
        </section>

        <!-- External Link -->
        <div v-if="paper.link" class="external-link">
          <el-link :href="paper.link" target="_blank" type="primary">
            查看原文
          </el-link>
        </div>
      </article>

      <!-- Notes Section -->
      <section class="notes-section">
        <div class="notes-header">
          <h3 class="section-heading">阅读笔记</h3>
        </div>
        <div class="note-input">
          <el-input
            v-model="newNote"
            type="textarea"
            :rows="3"
            placeholder="写下你的笔记..."
            resize="none"
          />
          <el-button
            type="primary"
            size="small"
            @click="addNote"
            :disabled="!newNote.trim()"
            class="note-add-btn"
          >
            添加笔记
          </el-button>
        </div>
        <el-timeline v-if="combinedNotes.length" class="notes-timeline">
          <el-timeline-item
            v-for="note in combinedNotes"
            :key="note.id"
            :timestamp="note.created_at?.slice(0, 10)"
            placement="top"
          >
            <el-card shadow="hover">
              <div v-if="note.editing">
                <el-input v-model="note.editContent" type="textarea" :rows="2" resize="none" />
                <div class="note-edit-actions">
                  <el-button size="small" type="primary" @click="saveNote(note)">保存</el-button>
                  <el-button size="small" @click="note.editing = false">取消</el-button>
                </div>
              </div>
              <div v-else>
                <p class="note-content">{{ note.content }}</p>
                <div class="note-actions">
                  <el-button size="small" text @click="startEdit(note)">编辑</el-button>
                  <el-button size="small" text type="danger" @click="deleteNote(note.id)">删除</el-button>
                </div>
              </div>
            </el-card>
          </el-timeline-item>
        </el-timeline>
        <EmptyState v-else text="暂无笔记" />
      </section>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { usePaperStore } from '@/stores/paper'
import { usePersonalStore } from '@/stores/personal'
import EmptyState from '@/components/common/EmptyState.vue'

const route = useRoute()
const router = useRouter()
const paperStore = usePaperStore()
const personalStore = usePersonalStore()

const paper = computed(() => paperStore.currentPaper)
const newNote = ref('')

const disciplineColorMap = {
  'Computer Science': { background: '#e8f5e9', borderColor: '#a5d6a7', color: '#2e7d32' },
  'Physics': { background: '#e3f2fd', borderColor: '#90caf9', color: '#1565c0' },
  'Biology': { background: '#fce4ec', borderColor: '#ef9a9a', color: '#c62828' },
  'Chemistry': { background: '#fff3e0', borderColor: '#ffcc80', color: '#e65100' },
  'Mathematics': { background: '#f3e5f5', borderColor: '#ce93d8', color: '#6a1b9a' },
  'Humanities': { background: '#e8eaf6', borderColor: '#9fa8da', color: '#283593' },
  'Engineering': { background: '#e0f2f1', borderColor: '#80cbc4', color: '#00695c' },
}

const disciplineStyle = computed(() => {
  const c = disciplineColorMap[paper.value?.discipline]
  if (c) return c
  return {}
})

const keywordList = computed(() => {
  if (!paper.value?.keywords) return []
  return paper.value.keywords.split(',').filter(Boolean)
})

const isBookmarked = computed(() => personalStore.isBookmarked(Number(route.params.id)))
const combinedNotes = ref([])

async function loadNotes() {
  await personalStore.fetchAll()
  combinedNotes.value = personalStore.notes
    .filter(n => n.paper_id === Number(route.params.id))
    .map(n => ({ ...n, editing: false, editContent: n.content }))
}

onMounted(async () => {
  await paperStore.fetchPaper(route.params.id)
  await loadNotes()
})

async function toggleBookmark() {
  await personalStore.toggleBookmark(paper.value)
}

async function addNote() {
  await personalStore.addNote(paper.value.id, newNote.value)
  newNote.value = ''
  await loadNotes()
}

function startEdit(note) {
  note.editing = true
  note.editContent = note.content
}

async function saveNote(note) {
  await personalStore.editNote(note.id, note.editContent)
  note.editing = false
  await loadNotes()
}

async function deleteNote(id) {
  await personalStore.removeNote(id)
  await loadNotes()
}

async function handleDelete() {
  await ElMessageBox.confirm('确定删除这篇论文吗？此操作不可恢复。', '确认删除', { type: 'warning' })
  await paperStore.remove(paper.value.id)
  router.push('/papers')
}
</script>

<style scoped>
.paper-detail {
  max-width: 720px;
  margin: 0 auto;
}

/* Top Bar */
.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.top-bar-actions {
  display: flex;
  gap: 8px;
}

/* Reading Content */
.reading-content {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 32px 36px;
}

.meta-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}

.year-badge {
  font-size: 13px;
  color: var(--text-muted);
}

.paper-title {
  font-size: 26px;
  font-weight: 700;
  color: var(--text);
  line-height: 1.35;
  margin-bottom: 12px;
}

.paper-authors {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.paper-keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}

.kw-pill {
  font-size: 12px;
  color: var(--text-secondary);
  background: var(--tag-bg);
  padding: 3px 10px;
  border-radius: 12px;
}

.section-heading {
  font-size: 15px;
  font-weight: 600;
  color: var(--text);
}

.paper-section {
  margin-bottom: 16px;
}

.abstract-text {
  font-size: 14px;
  line-height: 1.85;
  color: var(--text-secondary);
  margin-top: 8px;
}

.external-link {
  margin-top: 16px;
}

/* Notes Section */
.notes-section {
  margin-top: 24px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 24px 36px;
}

.notes-header {
  margin-bottom: 16px;
}

.note-input {
  position: relative;
}

.note-add-btn {
  margin-top: 8px;
}

.notes-timeline {
  margin-top: 16px;
}

.note-content {
  font-size: 14px;
  color: var(--text);
  line-height: 1.6;
}

.note-actions {
  margin-top: 6px;
  display: flex;
  justify-content: flex-end;
  gap: 4px;
}

.note-edit-actions {
  margin-top: 6px;
  display: flex;
  gap: 6px;
  justify-content: flex-end;
}
</style>
