<template>
  <div class="personal-lib">
    <h2 class="page-title">个人知识库</h2>
    <p class="page-desc">管理你的论文提交、收藏与阅读笔记</p>

    <el-tabs v-model="activeTab" @tab-change="onTabChange">
      <!-- Tab 1: 我的提交 -->
      <el-tab-pane label="我的提交" name="submissions">
        <LoadingSpinner v-if="store.loading" />
        <template v-else-if="store.myPapers.length">
          <div class="card-grid">
            <div v-for="paper in store.myPapers" :key="paper.id" class="card-item">
              <PaperCard :paper="paper" @click="$router.push(`/papers/${paper.id}`)" />
              <div class="card-actions">
                <el-button size="small" text type="primary" @click.stop="$router.push(`/papers/${paper.id}/edit`)">
                  编辑
                </el-button>
                <el-button size="small" text type="danger" @click.stop="handleDeletePaper(paper)">
                  删除
                </el-button>
              </div>
            </div>
          </div>
        </template>
        <EmptyState v-else text="还没有提交过论文" />
      </el-tab-pane>

      <!-- Tab 2: 我的收藏 (Mastery) -->
      <el-tab-pane label="我的收藏" name="bookmarks">
        <LoadingSpinner v-if="store.loading" />
        <template v-else-if="store.bookmarkedPapers.length">
          <!-- Mastery Stat Cards -->
          <div class="stat-cards">
            <div class="stat-card mastered-card">
              <div class="sc-body">
                <span class="sc-num">{{ mastery.masteredApplied }}</span>
                <span class="sc-label">已掌握/已应用</span>
              </div>
              <div class="sc-icon-wrap" style="color: #3d6b4f;">
                <el-icon :size="22"><CircleCheckFilled /></el-icon>
              </div>
            </div>
            <div class="stat-card inprogress-card">
              <div class="sc-body">
                <span class="sc-num">{{ mastery.inProgress }}</span>
                <span class="sc-label">进行中</span>
              </div>
              <div class="sc-icon-wrap" style="color: #e6a23c;">
                <el-icon :size="22"><Loading /></el-icon>
              </div>
            </div>
            <div class="stat-card pending-card">
              <div class="sc-body">
                <span class="sc-num">{{ mastery.notStarted }}</span>
                <span class="sc-label">未开始</span>
              </div>
              <div class="sc-icon-wrap" style="color: #909399;">
                <el-icon :size="22"><Clock /></el-icon>
              </div>
            </div>
            <div class="stat-card rate-card">
              <div class="sc-body">
                <span class="sc-num">{{ mastery.rate }}%</span>
                <span class="sc-label">整体掌握率</span>
              </div>
              <div class="sc-icon-wrap" style="color: #409eff;">
                <el-icon :size="22"><TrendCharts /></el-icon>
              </div>
            </div>
          </div>

          <!-- Bookmark List -->
          <div class="bookmark-list">
            <div
              v-for="paper in store.bookmarkedPapers"
              :key="paper.id"
              class="bookmark-item"
              :class="masteryBorderClass(paper.mastery)"
              @click="$router.push(`/papers/${paper.id}`)"
            >
              <div class="bi-left">
                <el-tag
                  size="small"
                  :style="getDisciplineTagStyle(paper.discipline)"
                >
                  {{ paper.discipline || '未知学科' }}
                </el-tag>
                <div class="bi-info">
                  <span class="bi-title">{{ paper.title }}</span>
                  <span class="bi-meta">{{ paper.authors }} &middot; {{ paper.year }}</span>
                </div>
              </div>
              <div class="bi-right" @click.stop>
                <!-- Mastery dropdown -->
                <el-select
                  :model-value="paper.mastery || 'unread'"
                  size="small"
                  class="mastery-select"
                  :class="masteryClass(paper.mastery)"
                  @change="(val) => handleMasteryChange(paper, val)"
                >
                  <el-option label="未开始" value="unread" />
                  <el-option label="阅读中" value="reading" />
                  <el-option label="理解中" value="understanding" />
                  <el-option label="已掌握 ✓" value="mastered" />
                  <el-option label="已应用 ✓✓" value="applied" />
                </el-select>
                <!-- Bookmark star toggle -->
                <el-button
                  :icon="isBookmarked(paper.id) ? 'StarFilled' : 'Star'"
                  size="small"
                  circle
                  :type="isBookmarked(paper.id) ? 'warning' : 'default'"
                  @click.stop="toggleBookmarkInternal(paper)"
                />
              </div>
            </div>
          </div>
        </template>
        <EmptyState v-else text="还没有收藏论文" />
      </el-tab-pane>

      <!-- Tab 3: 阅读笔记 -->
      <el-tab-pane label="阅读笔记" name="notes">
        <LoadingSpinner v-if="store.loading" />
        <template v-else-if="store.notes.length">
          <div class="notes-timeline-wrapper">
            <el-timeline>
              <el-timeline-item
                v-for="note in sortedNotes"
                :key="note.id"
                :timestamp="(note.updated_at || note.created_at || '').slice(0, 10)"
                placement="top"
                color="var(--accent)"
              >
                <el-card shadow="hover" class="note-card">
                  <div class="note-header">
                    <el-tag size="small" type="info">论文 #{{ note.paper_id }}</el-tag>
                    <div class="note-actions">
                      <el-button size="small" text @click="startEditNote(note)">
                        <el-icon><Edit /></el-icon>
                      </el-button>
                      <el-button size="small" text type="danger" @click="handleDeleteNote(note.id)">
                        <el-icon><Delete /></el-icon>
                      </el-button>
                    </div>
                  </div>
                  <div v-if="note.editing" class="note-edit-area">
                    <el-input
                      v-model="note.editContent"
                      type="textarea"
                      :rows="3"
                      resize="none"
                    />
                    <div class="note-edit-actions">
                      <el-button size="small" type="primary" @click="saveNoteEdit(note)">保存</el-button>
                      <el-button size="small" @click="note.editing = false">取消</el-button>
                    </div>
                  </div>
                  <p v-else class="note-content">{{ note.content }}</p>
                </el-card>
              </el-timeline-item>
            </el-timeline>
          </div>
        </template>
        <EmptyState v-else text="还没有写笔记" />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePersonalStore } from '@/stores/personal'
import { ElMessageBox, ElMessage } from 'element-plus'
import PaperCard from '@/components/paper/PaperCard.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import {
  CircleCheckFilled, Loading, Clock, TrendCharts,
  Edit, Delete,
} from '@element-plus/icons-vue'

const router = useRouter()
const store = usePersonalStore()
const activeTab = ref('submissions')

const disciplineTagStyles = {
  'Computer Science': { background: '#e8f5e9', borderColor: '#a5d6a7', color: '#2e7d32' },
  'Physics': { background: '#e3f2fd', borderColor: '#90caf9', color: '#1565c0' },
  'Mathematics': { background: '#f3e5f5', borderColor: '#ce93d8', color: '#6a1b9a' },
  'Biology': { background: '#fce4ec', borderColor: '#ef9a9a', color: '#c62828' },
  'Chemistry': { background: '#fff3e0', borderColor: '#ffcc80', color: '#e65100' },
  'Humanities': { background: '#e8eaf6', borderColor: '#9fa8da', color: '#283593' },
  'Engineering': { background: '#e0f2f1', borderColor: '#80cbc4', color: '#00695c' },
}

function getDisciplineTagStyle(discipline) {
  return disciplineTagStyles[discipline] || {}
}

const mastery = computed(() => store.masteryStats)

const sortedNotes = computed(() => {
  return [...store.notes]
    .map(n => ({ ...n, editing: false, editContent: n.content }))
    .sort((a, b) => {
      const da = a.updated_at || a.created_at || ''
      const db = b.updated_at || b.created_at || ''
      return db.localeCompare(da)
    })
})

function masteryClass(level) {
  return 'mastery-' + (level || 'unread')
}

function masteryBorderClass(level) {
  if (level === 'mastered' || level === 'applied') return 'border-mastered'
  if (level === 'understanding') return 'border-understanding'
  if (level === 'reading') return 'border-reading'
  return 'border-unread'
}

function isBookmarked(paperId) {
  return store.isBookmarked(paperId)
}

async function toggleBookmarkInternal(paper) {
  await store.toggleBookmark(paper)
}

async function handleMasteryChange(paper, level) {
  try {
    await store.setMastery(paper.id, level)
    paper.mastery = level
    ElMessage.success('掌握程度已更新')
  } catch {
    ElMessage.error('更新失败')
  }
}

async function handleDeletePaper(paper) {
  try {
    await ElMessageBox.confirm('确定删除这篇论文吗？', '确认删除', { type: 'warning' })
    const { usePaperStore } = await import('@/stores/paper')
    const paperStore = usePaperStore()
    await paperStore.remove(paper.id)
    store.myPapers = store.myPapers.filter(p => p.id !== paper.id)
    ElMessage.success('已删除')
  } catch {}
}

// Note editing
function startEditNote(note) {
  note.editing = true
  note.editContent = note.content
}

async function saveNoteEdit(note) {
  await store.editNote(note.id, note.editContent)
  note.editing = false
}

async function handleDeleteNote(id) {
  try {
    await ElMessageBox.confirm('确定删除这条笔记吗？', '确认删除', { type: 'warning' })
    await store.removeNote(id)
    ElMessage.success('已删除')
  } catch {}
}

function onTabChange() {
  store.fetchAll()
}

onMounted(() => {
  store.fetchAll()
})
</script>

<style scoped>
.personal-lib {
  max-width: 1080px;
  margin: 0 auto;
}

.page-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text);
  margin-bottom: 4px;
}

.page-desc {
  font-size: 13px;
  color: var(--text-muted);
  margin-bottom: 16px;
}

/* Card Grid */
.card-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.card-item {
  display: flex;
  flex-direction: column;
}

.card-actions {
  display: flex;
  justify-content: flex-end;
  gap: 4px;
  padding: 4px 8px 0;
}

/* Stat Cards */
.stat-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px 18px;
}

.sc-body {
  display: flex;
  flex-direction: column;
}

.sc-num {
  font-size: 26px;
  font-weight: 700;
  color: var(--text);
  line-height: 1;
}

.sc-label {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.sc-icon-wrap {
  opacity: 0.7;
}

/* Bookmark List */
.bookmark-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.bookmark-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-left-width: 4px;
  border-radius: 8px;
  cursor: pointer;
  transition: box-shadow 0.15s;
}

.bookmark-item:hover {
  box-shadow: 0 2px 10px rgba(0,0,0,0.06);
}

/* Mastery border colors */
.border-unread { border-left-color: #c0c4cc; }
.border-reading { border-left-color: #e6a23c; }
.border-understanding { border-left-color: #5b8c5a; }
.border-mastered { border-left-color: #3d6b4f; }

.bi-left {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
  min-width: 0;
}

.bi-info {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.bi-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.bi-meta {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 2px;
}

.bi-right {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

/* Mastery select styles */
.mastery-select {
  width: 120px;
}

.mastery-select :deep(.el-input__wrapper) {
  transition: border-color 0.2s;
}

:deep(.mastery-unread .el-input__wrapper) { border-color: #c0c4cc; }
:deep(.mastery-reading .el-input__wrapper) { border-color: #e6a23c; }
:deep(.mastery-understanding .el-input__wrapper) { border-color: #5b8c5a; }
:deep(.mastery-mastered .el-input__wrapper) { border-color: #3d6b4f; background: #f0faf0; }
:deep(.mastery-applied .el-input__wrapper) { border-color: #3d6b4f; background: #e8f5e9; }

/* Notes */
.notes-timeline-wrapper {
  padding: 12px 0;
}

.note-card {
  border: 1px solid var(--border);
}

.note-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.note-actions {
  display: flex;
  gap: 2px;
}

.note-content {
  font-size: 14px;
  color: var(--text);
  line-height: 1.65;
}

.note-edit-area {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.note-edit-actions {
  display: flex;
  gap: 6px;
  justify-content: flex-end;
}

@media (max-width: 768px) {
  .stat-cards {
    grid-template-columns: repeat(2, 1fr);
  }
  .card-grid {
    grid-template-columns: 1fr;
  }
}
</style>
