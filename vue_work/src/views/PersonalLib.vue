<template>
  <div class="personal-lib">
    <h2>个人知识库</h2>
    <el-tabs @tab-change="store.fetchAll()">
      <el-tab-pane label="我的提交">
        <LoadingSpinner v-if="store.loading" />
        <EmptyState v-else-if="!store.myPapers.length" text="还没有提交过论文" />
        <el-row v-else :gutter="16">
          <el-col v-for="paper in store.myPapers" :key="paper.id" :xs="24" :sm="12" :md="8" style="margin-bottom: 16px">
            <PaperCard :paper="paper" @click="$router.push(`/papers/${paper.id}`)" />
          </el-col>
        </el-row>
      </el-tab-pane>

      <el-tab-pane label="我的收藏">
        <LoadingSpinner v-if="store.loading" />
        <EmptyState v-else-if="!store.bookmarkedPapers.length" text="还没有收藏论文" />
        <el-row v-else :gutter="16">
          <el-col v-for="paper in store.bookmarkedPapers" :key="paper.id" :xs="24" :sm="12" :md="8" style="margin-bottom: 16px">
            <PaperCard :paper="paper" @click="$router.push(`/papers/${paper.id}`)" />
          </el-col>
        </el-row>
      </el-tab-pane>

      <el-tab-pane label="阅读笔记">
        <LoadingSpinner v-if="store.loading" />
        <EmptyState v-else-if="!store.notes.length" text="还没有写笔记" />
        <el-timeline v-else>
          <el-timeline-item
            v-for="note in store.notes"
            :key="note.id"
            :timestamp="note.updated_at?.slice(0, 10)"
            placement="top"
          >
            <el-card>
              <div class="note-content">
                <el-tag size="small" type="info">论文 #{{ note.paper_id }}</el-tag>
                <p style="margin-top: 6px;">{{ note.content }}</p>
              </div>
            </el-card>
          </el-timeline-item>
        </el-timeline>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { usePersonalStore } from '@/stores/personal'
import PaperCard from '@/components/paper/PaperCard.vue'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import EmptyState from '@/components/common/EmptyState.vue'

const store = usePersonalStore()
onMounted(() => store.fetchAll())
</script>

<style scoped>
.personal-lib h2 { margin-bottom: 16px; }
</style>
