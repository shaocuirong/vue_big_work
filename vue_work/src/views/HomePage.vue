<template>
  <div class="home-page">
    <div class="hero-section">
      <h1>知识星图</h1>
      <p>探索学术前沿，连接知识宇宙</p>
      <div class="hero-stats">
        <div class="stat-item">
          <span class="stat-num">{{ stats.paperCount }}</span>
          <span class="stat-label">论文总数</span>
        </div>
        <div class="stat-item">
          <span class="stat-num">{{ stats.disciplineCount }}</span>
          <span class="stat-label">学科分类</span>
        </div>
        <div class="stat-item">
          <span class="stat-num">{{ wsStore.newPapers.length }}</span>
          <span class="stat-label">最新推送</span>
        </div>
      </div>
    </div>
    <StarMap3D :papers="papers" @select="goDetail" />
  </div>
</template>

<script setup>
import { reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePaperStore } from '@/stores/paper'
import { useWebSocketStore } from '@/stores/websocket'
import StarMap3D from '@/components/three/StarMap3D.vue'

const router = useRouter()
const paperStore = usePaperStore()
const wsStore = useWebSocketStore()

const papers = reactive([])
const stats = reactive({ paperCount: 0, disciplineCount: 7 })

onMounted(async () => {
  await paperStore.fetchPapers()
  papers.push(...paperStore.papers)
  stats.paperCount = paperStore.total
})

function goDetail(paper) {
  router.push(`/papers/${paper.id}`)
}
</script>

<style scoped>
.home-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 100px);
}
.hero-section {
  text-align: center;
  padding: 20px 0 10px;
}
.hero-section h1 {
  font-size: 28px;
  background: linear-gradient(135deg, #409eff, #764ba2);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.hero-section p {
  color: #999;
  margin-top: 4px;
}
.hero-stats {
  display: flex;
  justify-content: center;
  gap: 40px;
  margin-top: 12px;
}
.stat-item {
  display: flex;
  flex-direction: column;
}
.stat-num {
  font-size: 24px;
  font-weight: bold;
  color: #409eff;
}
.stat-label {
  font-size: 12px;
  color: #999;
}
</style>
