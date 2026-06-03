<template>
  <div class="paper-detail" v-loading="paperStore.loading">
    <el-page-header @back="$router.back()" :content="paper?.title || '论文详情'" />

    <template v-if="paper">
      <el-card class="detail-card">
        <div class="paper-meta">
          <el-tag>{{ paper.discipline }}</el-tag>
          <el-rate :model-value="paper.importance" disabled show-score text-color="#ff9900" />
          <span class="year">{{ paper.year }}</span>
        </div>
        <p class="authors">{{ paper.authors }}</p>

        <el-divider />
        <h3>摘要</h3>
        <p class="abstract">{{ paper.abstract || '暂无摘要' }}</p>

        <div v-if="paper.keywords" class="keywords">
          <el-tag v-for="kw in paper.keywords.split(',')" :key="kw" size="small" type="info" style="margin: 2px;">
            {{ kw.trim() }}
          </el-tag>
        </div>

        <div v-if="paper.link" class="link">
          <el-link :href="paper.link" target="_blank" type="primary">查看原文</el-link>
        </div>

        <div class="actions">
          <el-button
            :type="isBookmarked ? 'warning' : 'default'"
            @click="toggleBookmark"
            :icon="isBookmarked ? 'StarFilled' : 'Star'"
          >
            {{ isBookmarked ? '已收藏' : '收藏' }}
          </el-button>
          <el-button type="primary" @click="$router.push(`/papers/${paper.id}/edit`)">编辑</el-button>
          <el-button type="danger" @click="handleDelete">删除</el-button>
        </div>
      </el-card>

      <el-card class="notes-card">
        <template #header><h3>阅读笔记</h3></template>
        <div class="note-input">
          <el-input v-model="newNote" type="textarea" :rows="3" placeholder="写下你的笔记..." />
          <el-button type="primary" @click="addNote" :disabled="!newNote.trim()" style="margin-top: 8px;">添加笔记</el-button>
        </div>
        <el-timeline v-if="combinedNotes.length" style="margin-top: 16px;">
          <el-timeline-item
            v-for="note in combinedNotes"
            :key="note.id"
            :timestamp="note.created_at?.slice(0, 10)"
            placement="top"
          >
            <el-card>
              <div v-if="note.editing">
                <el-input v-model="note.editContent" type="textarea" :rows="2" />
                <div style="margin-top: 6px;">
                  <el-button size="small" type="primary" @click="saveNote(note)">保存</el-button>
                  <el-button size="small" @click="note.editing = false">取消</el-button>
                </div>
              </div>
              <div v-else>
                <p>{{ note.content }}</p>
                <div class="note-actions">
                  <el-button size="small" text @click="startEdit(note)">编辑</el-button>
                  <el-button size="small" text type="danger" @click="deleteNote(note.id)">删除</el-button>
                </div>
              </div>
            </el-card>
          </el-timeline-item>
        </el-timeline>
        <EmptyState v-else text="暂无笔记" />
      </el-card>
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
.paper-detail { max-width: 900px; margin: 0 auto; }
.detail-card { margin-top: 16px; }
.paper-meta { display: flex; align-items: center; gap: 12px; }
.authors { color: #999; margin-top: 8px; }
.abstract { color: #555; line-height: 1.8; margin-top: 8px; }
.keywords { margin-top: 12px; }
.link { margin-top: 12px; }
.actions { margin-top: 16px; display: flex; gap: 8px; }
.notes-card { margin-top: 16px; }
.note-actions { margin-top: 6px; text-align: right; }
.year { color: #999; font-size: 13px; }
</style>
