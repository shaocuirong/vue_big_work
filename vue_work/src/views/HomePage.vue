<template>
  <div class="home-page">
    <!-- Left Filter Panel -->
    <aside class="filter-panel">
      <h3 class="filter-title">筛选条件</h3>

      <!-- Discipline multi-select -->
      <div class="filter-section">
        <label class="filter-section-label">学科分类</label>
        <div class="discipline-list">
          <el-checkbox
            v-for="d in disciplines"
            :key="d.value"
            :model-value="activeDisciplines"
            :label="d.value"
            :value="d.value"
            @change="onDisciplineChange(d.value)"
          >
            <span class="discipline-dot" :style="{ background: d.color }"></span>
            {{ d.label }}
            <span class="discipline-count">({{ d.count }})</span>
          </el-checkbox>
        </div>
      </div>

      <!-- Year Range -->
      <div class="filter-section">
        <label class="filter-section-label">年份范围</label>
        <div class="year-row">
          <el-input-number v-model="filterYearFrom" :min="1900" :max="2026" placeholder="起始" size="small" controls-position="right" class="year-input" />
          <span class="year-sep">—</span>
          <el-input-number v-model="filterYearTo" :min="1900" :max="2026" placeholder="结束" size="small" controls-position="right" class="year-input" />
        </div>
      </div>

      <!-- Connection Types -->
      <div class="filter-section">
        <label class="filter-section-label">关联类型</label>
        <div class="relation-list">
          <el-checkbox
            v-for="r in relationTypes"
            :key="r.value"
            :model-value="activeRelations"
            :label="r.value"
            :value="r.value"
            @change="onRelationChange(r.value)"
          >
            <span class="relation-preview" :class="r.cssClass"></span>
            {{ r.label }}
          </el-checkbox>
        </div>
      </div>

      <!-- Importance Min -->
      <div class="filter-section">
        <label class="filter-section-label">重要程度 ≥ {{ filterImportance }} 星</label>
        <el-slider
          v-model="filterImportance"
          :min="0"
          :max="5"
          :step="1"
          show-stops
          :marks="importanceMarks"
        />
      </div>

      <el-button type="primary" class="apply-btn" @click="applyFilters" :loading="graphStore.loading">
        应用筛选
      </el-button>
    </aside>

    <!-- Main 3D Area -->
    <section class="graph-area">
      <!-- Top Right Summary Cards -->
      <div class="summary-cards">
        <div class="summary-card">
          <span class="summary-num">{{ graphStore.nodeCount }}</span>
          <span class="summary-label">节点</span>
        </div>
        <div class="summary-card">
          <span class="summary-num">{{ graphStore.linkCount }}</span>
          <span class="summary-label">关联</span>
        </div>
      </div>

      <!-- 3D Container -->
      <div ref="containerRef" class="three-container">
        <div v-if="tooltip.visible" class="graph-tooltip" :style="tooltipStyle">
          <strong>{{ tooltip.title }}</strong>
          <span class="tt-discipline">{{ tooltip.discipline }}</span>
          <span class="tt-stars">{{ '★'.repeat(tooltip.importance) }}{{ '☆'.repeat(5 - tooltip.importance) }}</span>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="graphStore.loading" class="graph-loading-overlay">
        <LoadingSpinner text="加载图谱数据..." />
      </div>

      <!-- Error State -->
      <ErrorDisplay
        v-if="graphStore.error"
        :message="graphStore.error"
        @retry="applyFilters"
        class="graph-error"
      />

      <!-- Bottom Timeline Slider -->
      <div class="timeline-bar">
        <el-button size="small" :icon="isPlaying ? 'VideoPause' : 'VideoPlay'" circle @click="togglePlay" />
        <span class="timeline-label">{{ timelineYear }}</span>
        <el-slider
          v-model="timelineYear"
          :min="timelineMin"
          :max="timelineMax"
          :step="1"
          class="timeline-slider"
          :marks="timelineMarks"
          @change="onTimelineChange"
        />
      </div>

      <!-- Bottom Right Zoom Controls -->
      <div class="zoom-controls">
        <el-button size="small" circle @click="zoomIn">
          <el-icon><ZoomIn /></el-icon>
        </el-button>
        <el-button size="small" circle @click="zoomOut">
          <el-icon><ZoomOut /></el-icon>
        </el-button>
        <el-button size="small" circle @click="resetView">
          <el-icon><RefreshRight /></el-icon>
        </el-button>
      </div>
    </section>

    <!-- Right Detail Drawer -->
    <el-drawer
      v-model="drawerVisible"
      title="论文详情"
      direction="rtl"
      size="400px"
      :before-close="closeDrawer"
    >
      <template v-if="selectedNode">
        <div class="drawer-body">
          <div class="drawer-meta">
            <el-tag :style="disciplineTagStyle" size="small">{{ selectedNode.discipline }}</el-tag>
            <el-rate :model-value="selectedNode.importance" disabled size="small" show-score text-color="#ff9900" />
          </div>
          <h3 class="drawer-title">{{ selectedNode.title }}</h3>
          <p class="drawer-authors">{{ selectedNode.authors }} &middot; {{ selectedNode.year }}</p>
          <el-divider />
          <p class="drawer-abstract">{{ selectedNode.abstract || '暂无摘要' }}</p>

          <!-- Related Papers -->
          <div v-if="relatedPapers.length" class="related-section">
            <h4 class="related-heading">相关论文</h4>
            <div v-for="rp in relatedPapers" :key="rp.id" class="related-item">
              <el-tag size="small" type="info">{{ rp.relationLabel }}</el-tag>
              <span class="related-title">{{ rp.title }}</span>
            </div>
          </div>
        </div>
        <div class="drawer-actions">
          <el-button type="primary" @click="goDetail">查看详情</el-button>
          <el-button
            :type="isDrawerBookmarked ? 'warning' : 'default'"
            @click="toggleDrawerBookmark"
          >
            {{ isDrawerBookmarked ? '已收藏' : '收藏' }}
          </el-button>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useGraphStore } from '@/stores/graph'
import { usePersonalStore } from '@/stores/personal'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import ErrorDisplay from '@/components/common/ErrorDisplay.vue'
import { ZoomIn, ZoomOut, RefreshRight } from '@element-plus/icons-vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

const router = useRouter()
const graphStore = useGraphStore()
const personalStore = usePersonalStore()

// ── Filters ──
const disciplines = [
  { value: 'Computer Science', label: '计算机科学', color: '#43a047', count: 0 },
  { value: 'Physics', label: '物理学', color: '#1e88e5', count: 0 },
  { value: 'Mathematics', label: '数学', color: '#8e24aa', count: 0 },
  { value: 'Biology', label: '生物学', color: '#e53935', count: 0 },
  { value: 'Chemistry', label: '化学', color: '#fb8c00', count: 0 },
  { value: 'Humanities', label: '人文学科', color: '#3949ab', count: 0 },
  { value: 'Engineering', label: '工程学', color: '#00897b', count: 0 },
]

const relationTypes = [
  { value: 'citation', label: '引用关系', cssClass: 'rel-solid' },
  { value: 'co_citation', label: '共同引用', cssClass: 'rel-dashed' },
  { value: 'shared_keywords', label: '同关键词', cssClass: 'rel-dotted' },
]

const activeDisciplines = ref([])
const activeRelations = ref([])
const filterYearFrom = ref(null)
const filterYearTo = ref(null)
const filterImportance = ref(0)

const importanceMarks = {
  0: '不限',
  1: '★',
  2: '★★',
  3: '★★★',
  4: '★★★★',
  5: '★★★★★',
}

function onDisciplineChange(val) {
  if (activeDisciplines.value.includes(val)) {
    activeDisciplines.value = activeDisciplines.value.filter(v => v !== val)
  } else {
    activeDisciplines.value = [...activeDisciplines.value, val]
  }
}

function onRelationChange(val) {
  if (activeRelations.value.includes(val)) {
    activeRelations.value = activeRelations.value.filter(v => v !== val)
  } else {
    activeRelations.value = [...activeRelations.value, val]
  }
}

function applyFilters() {
  graphStore.fetchGraph({
    discipline: activeDisciplines.value,
    year_from: filterYearFrom.value,
    year_to: filterYearTo.value,
    importance_min: filterImportance.value > 0 ? filterImportance.value : null,
    relation_types: activeRelations.value,
  })
}

// ── Timeline ──
const timelineYear = ref(2024)
const timelineMin = ref(1990)
const timelineMax = ref(2026)
const isPlaying = ref(false)
let playTimer = null

const timelineMarks = computed(() => {
  const marks = {}
  marks[timelineMin.value] = String(timelineMin.value)
  marks[timelineMax.value] = String(timelineMax.value)
  return marks
})

function togglePlay() {
  isPlaying.value = !isPlaying.value
  if (isPlaying.value) {
    const run = () => {
      if (!isPlaying.value) return
      if (timelineYear.value < timelineMax.value) {
        timelineYear.value++
      } else {
        timelineYear.value = timelineMin.value
      }
      onTimelineChange()
      playTimer = setTimeout(run, 800)
    }
    playTimer = setTimeout(run, 800)
  } else {
    clearTimeout(playTimer)
  }
}

function onTimelineChange() {
  // filter visualization by year
  filterYearTo.value = timelineYear.value
  filterYearFrom.value = timelineMin.value
  applyFilters()
}

// ── Drawer ──
const drawerVisible = ref(false)
const selectedNode = ref(null)

const disciplineColorMap = {
  'Computer Science': { background: '#e8f5e9', borderColor: '#a5d6a7', color: '#2e7d32' },
  'Physics': { background: '#e3f2fd', borderColor: '#90caf9', color: '#1565c0' },
  'Biology': { background: '#fce4ec', borderColor: '#ef9a9a', color: '#c62828' },
  'Chemistry': { background: '#fff3e0', borderColor: '#ffcc80', color: '#e65100' },
  'Mathematics': { background: '#f3e5f5', borderColor: '#ce93d8', color: '#6a1b9a' },
  'Humanities': { background: '#e8eaf6', borderColor: '#9fa8da', color: '#283593' },
  'Engineering': { background: '#e0f2f1', borderColor: '#80cbc4', color: '#00695c' },
}

const disciplineTagStyle = computed(() => {
  const c = disciplineColorMap[selectedNode.value?.discipline]
  if (c) return c
  return {}
})

const relatedPapers = computed(() => {
  if (!selectedNode.value || !graphStore.links) return []
  const nodeId = selectedNode.value.id
  const related = []
  for (const link of graphStore.links) {
    if (link.source === nodeId || link.target === nodeId) {
      const otherId = link.source === nodeId ? link.target : link.source
      const otherNode = graphStore.nodes.find(n => n.id === otherId)
      if (otherNode) {
        const relationLabelMap = {
          citation: '引用',
          co_citation: '共同引用',
          shared_keywords: '同关键词',
        }
        related.push({
          ...otherNode,
          relationLabel: relationLabelMap[link.relation_type] || link.relation_type || '关联',
        })
      }
    }
  }
  return related.slice(0, 10)
})

const isDrawerBookmarked = computed(() => {
  if (!selectedNode.value) return false
  return personalStore.isBookmarked(selectedNode.value.id)
})

async function toggleDrawerBookmark() {
  if (!selectedNode.value) return
  await personalStore.toggleBookmark(selectedNode.value)
}

function goDetail() {
  if (selectedNode.value) {
    drawerVisible.value = false
    router.push(`/papers/${selectedNode.value.id}`)
  }
}

function closeDrawer() {
  drawerVisible.value = false
  selectedNode.value = null
}

// ── Three.js 3D Scene ──
const containerRef = ref(null)

const nodeColorMap = {
  'Computer Science': 0x43a047,
  'Physics': 0x1e88e5,
  'Mathematics': 0x8e24aa,
  'Biology': 0xe53935,
  'Chemistry': 0xfb8c00,
  'Humanities': 0x3949ab,
  'Engineering': 0x00897b,
}

const linkStyleMap = {
  citation: { color: 0x3d6b4f, dashSize: 0, dashOffset: 0 },
  co_citation: { color: 0xe6a23c, dashSize: 0.3, dashOffset: 0.3 },
  shared_keywords: { color: 0x8c7a5a, dashSize: 0.15, dashOffset: 0.15 },
}

let scene, camera, renderer, controls, nodesGroup, linksGroup, raycaster, mouse
let animationId
let hoveredNode = null

const tooltip = reactive({ visible: false, title: '', discipline: '', importance: 0, x: 0, y: 0 })
const tooltipStyle = computed(() => ({ left: tooltip.x + 'px', top: tooltip.y + 'px' }))

function initScene() {
  const container = containerRef.value
  if (!container) return

  const width = container.clientWidth
  const height = container.clientHeight

  scene = new THREE.Scene()
  scene.background = new THREE.Color(varToHex('--bg', '#faf8f5'))

  camera = new THREE.PerspectiveCamera(55, width / height, 0.1, 1000)
  camera.position.set(0, 3, 14)

  renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setSize(width, height)
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  container.appendChild(renderer.domElement)

  // Lights
  scene.add(new THREE.AmbientLight(0xffffff, 0.6))
  const dirLight = new THREE.DirectionalLight(0xffffff, 0.8)
  dirLight.position.set(10, 15, 10)
  scene.add(dirLight)

  // Orbit Controls
  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.08
  controls.minDistance = 4
  controls.maxDistance = 25
  controls.autoRotate = true
  controls.autoRotateSpeed = 0.4
  controls.maxPolarAngle = Math.PI * 0.8

  // Groups
  linksGroup = new THREE.Group()
  nodesGroup = new THREE.Group()
  scene.add(linksGroup)
  scene.add(nodesGroup)

  // Soft background particles
  const particlesGeo = new THREE.BufferGeometry()
  const particlePositions = []
  for (let i = 0; i < 200; i++) {
    particlePositions.push((Math.random() - 0.5) * 30)
    particlePositions.push((Math.random() - 0.5) * 30)
    particlePositions.push((Math.random() - 0.5) * 30)
  }
  particlesGeo.setAttribute('position', new THREE.Float32BufferAttribute(particlePositions, 3))
  const particlesMat = new THREE.PointsMaterial({ color: 0xdbc9a0, size: 0.04, transparent: true, opacity: 0.6 })
  scene.add(new THREE.Points(particlesGeo, particlesMat))

  // Raycaster
  raycaster = new THREE.Raycaster()
  raycaster.params.Points.threshold = 0.5
  mouse = new THREE.Vector2()

  renderer.domElement.addEventListener('mousemove', onMouseMove)
  renderer.domElement.addEventListener('click', onNodeClick)
  window.addEventListener('resize', onResize)
}

function varToHex(varName, fallback) {
  const value = getComputedStyle(document.documentElement).getPropertyValue(varName).trim()
  if (value && value.startsWith('#')) return value
  return fallback
}

function createGraph() {
  // Clear existing
  [nodesGroup, linksGroup].forEach(group => {
    while (group.children.length) {
      const c = group.children[0]
      if (c.geometry) c.geometry.dispose()
      if (c.material) c.material.dispose()
      group.remove(c)
    }
  })

  if (!graphStore.nodes.length) return

  // Transform node positions into 3D space
  const nodeCount = graphStore.nodes.length
  if (nodeCount === 0) return

  // Create a force-like layout using Fibonacci sphere (gives nice even distribution)
  const radius = 5
  const nodeMap = {}
  const positions = []

  // Use stored positions if available, otherwise compute layout
  graphStore.nodes.forEach((node, i) => {
    let x, y, z
    if (node.x !== undefined) {
      // Use precomputed positions scaled to our 3D space
      x = (node.x || 0) * 8 - 4
      y = (node.y || 0) * 8 - 4
      z = (node.z || 0) * 8 - 4
    } else {
      // Fibonacci sphere
      const phi = Math.acos(1 - 2 * (i + 0.5) / nodeCount)
      const theta = Math.PI * (1 + Math.sqrt(5)) * i
      x = radius * Math.sin(phi) * Math.cos(theta)
      y = radius * Math.sin(phi) * Math.sin(theta)
      z = radius * Math.cos(phi)
    }
    positions.push({ x, y, z })
    nodeMap[node.id] = i
  })

  // Create nodes
  graphStore.nodes.forEach((node, i) => {
    const pos = positions[i]
    const importance = node.importance || 1
    const size = 0.18 + importance * 0.08
    const color = nodeColorMap[node.discipline] || 0x8c7a5a

    const geo = new THREE.SphereGeometry(size, 20, 20)
    const mat = new THREE.MeshStandardMaterial({
      color,
      roughness: 0.35,
      metalness: 0.15,
      emissive: color,
      emissiveIntensity: 0.2,
    })
    const mesh = new THREE.Mesh(geo, mat)
    mesh.position.set(pos.x, pos.y, pos.z)
    mesh.userData = { node, id: node.id, baseColor: color, isNode: true }
    nodesGroup.add(mesh)
  })

  // Create links
  graphStore.links.forEach(link => {
    const sourceIdx = nodeMap[link.source]
    const targetIdx = nodeMap[link.target]
    if (sourceIdx === undefined || targetIdx === undefined) return

    const srcPos = positions[sourceIdx]
    const tgtPos = positions[targetIdx]

    const start = new THREE.Vector3(srcPos.x, srcPos.y, srcPos.z)
    const end = new THREE.Vector3(tgtPos.x, tgtPos.y, tgtPos.z)
    const mid = new THREE.Vector3().addVectors(start, end).multiplyScalar(0.5)

    const direction = new THREE.Vector3().subVectors(end, start)
    const length = direction.length()

    const style = linkStyleMap[link.relation_type] || linkStyleMap.citation

    // Use dashed line for co_citation and shared_keywords
    if (style.dashSize > 0) {
      const points = [start, end]
      const lineGeo = new THREE.BufferGeometry().setFromPoints(points)
      const lineMat = new THREE.LineDashedMaterial({
        color: style.color,
        dashSize: style.dashSize * 2,
        gapSize: style.dashSize,
        linewidth: 1,
        transparent: true,
        opacity: 0.6,
      })
      const line = new THREE.Line(lineGeo, lineMat)
      line.computeLineDistances()
      linksGroup.add(line)
    } else {
      const points = [start, end]
      const lineGeo = new THREE.BufferGeometry().setFromPoints(points)
      const lineMat = new THREE.LineBasicMaterial({
        color: style.color,
        linewidth: 1,
        transparent: true,
        opacity: 0.55,
      })
      linksGroup.add(new THREE.Line(lineGeo, lineMat))
    }
  })
}

function onMouseMove(event) {
  if (!containerRef.value) return
  const rect = containerRef.value.getBoundingClientRect()
  mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1
  mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1

  raycaster.setFromCamera(mouse, camera)
  const intersects = raycaster.intersectObjects(nodesGroup.children, false)

  // Reset previous hover
  if (hoveredNode) {
    hoveredNode.material.emissive.set(hoveredNode.material.color)
    hoveredNode.material.emissiveIntensity = 0.2
    hoveredNode = null
  }

  if (intersects.length > 0) {
    const obj = intersects[0].object
    if (obj.userData.isNode) {
      hoveredNode = obj
      obj.material.emissive.set(0xffffff)
      obj.material.emissiveIntensity = 0.7

      const node = obj.userData.node
      tooltip.title = node.title || '未知标题'
      tooltip.discipline = node.discipline || '未知学科'
      tooltip.importance = node.importance || 0
      tooltip.x = event.clientX - containerRef.value.getBoundingClientRect().left + 15
      tooltip.y = event.clientY - containerRef.value.getBoundingClientRect().top - 10
      tooltip.visible = true
      containerRef.value.style.cursor = 'pointer'
    } else {
      tooltip.visible = false
      containerRef.value.style.cursor = 'grab'
    }
  } else {
    tooltip.visible = false
    containerRef.value.style.cursor = 'default'
  }
}

function onNodeClick(event) {
  if (!containerRef.value) return
  const rect = containerRef.value.getBoundingClientRect()
  mouse.x = ((event.clientX - rect.left) / rect.width) * 2 - 1
  mouse.y = -((event.clientY - rect.top) / rect.height) * 2 + 1

  raycaster.setFromCamera(mouse, camera)
  const intersects = raycaster.intersectObjects(nodesGroup.children, false)
  if (intersects.length > 0) {
    const obj = intersects[0].object
    if (obj.userData.isNode) {
      selectedNode.value = obj.userData.node
      drawerVisible.value = true
    }
  }
}

function animate() {
  animationId = requestAnimationFrame(animate)
  controls.update()
  renderer.render(scene, camera)
}

function onResize() {
  if (!containerRef.value) return
  const w = containerRef.value.clientWidth
  const h = containerRef.value.clientHeight
  camera.aspect = w / h
  camera.updateProjectionMatrix()
  renderer.setSize(w, h)
}

// Zoom controls
function zoomIn() {
  camera.position.multiplyScalar(0.85)
}
function zoomOut() {
  camera.position.multiplyScalar(1.15)
}
function resetView() {
  camera.position.set(0, 3, 14)
  controls.target.set(0, 0, 0)
  controls.update()
}

// Watch graph data changes
watch(
  () => [graphStore.nodes, graphStore.links],
  () => {
    if (scene) createGraph()
  },
  { deep: true }
)

onMounted(async () => {
  initScene()
  animate()
  await graphStore.fetchGraph()
  if (scene) createGraph()
  // Fetch disciplines count
  try {
    await personalStore.fetchAll()
  } catch {}
})

onUnmounted(() => {
  cancelAnimationFrame(animationId)
  clearTimeout(playTimer)
  window.removeEventListener('resize', onResize)
  if (renderer) {
    renderer.domElement.removeEventListener('mousemove', onMouseMove)
    renderer.domElement.removeEventListener('click', onNodeClick)
    renderer.dispose()
  }
  if (scene) {
    scene.traverse(obj => {
      if (obj.geometry) obj.geometry.dispose()
      if (obj.material) obj.material.dispose()
    })
  }
})
</script>

<style scoped>
.home-page {
  display: flex;
  height: calc(100vh - 100px);
  gap: 0;
  position: relative;
}

/* ── Left Filter Panel ── */
.filter-panel {
  width: 200px;
  flex-shrink: 0;
  background: var(--surface);
  border-right: 1px solid var(--border);
  padding: 16px 12px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.filter-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 8px;
}

.filter-section {
  margin-bottom: 10px;
}

.filter-section-label {
  font-size: 12px;
  font-weight: 500;
  color: var(--text-muted);
  display: block;
  margin-bottom: 4px;
}

.discipline-list,
.relation-list {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.discipline-list :deep(.el-checkbox) {
  font-size: 12px;
  height: 26px;
}

.discipline-list :deep(.el-checkbox__label) {
  font-size: 12px;
}

.discipline-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 6px;
  vertical-align: middle;
}

.discipline-count {
  color: var(--text-muted);
  font-size: 11px;
}

.relation-preview {
  display: inline-block;
  width: 20px;
  height: 2px;
  margin-right: 6px;
  vertical-align: middle;
}

.rel-solid { background: var(--accent); }
.rel-dashed { background: repeating-linear-gradient(90deg, var(--warn) 0px, var(--warn) 4px, transparent 4px, transparent 7px); }
.rel-dotted { background: repeating-linear-gradient(90deg, var(--text-muted) 0px, var(--text-muted) 2px, transparent 2px, transparent 5px); }

.year-row {
  display: flex;
  align-items: center;
  gap: 4px;
}

.year-input {
  width: 85px;
}

.year-sep {
  color: var(--text-muted);
  font-size: 12px;
}

.relation-list :deep(.el-checkbox) {
  font-size: 12px;
  height: 26px;
}

.apply-btn {
  width: 100%;
  margin-top: 8px;
}

/* ── Graph Area ── */
.graph-area {
  flex: 1;
  position: relative;
  overflow: hidden;
}

.three-container {
  width: 100%;
  height: 100%;
  position: relative;
}

.three-container canvas {
  display: block;
}

/* Summary Cards */
.summary-cards {
  position: absolute;
  top: 12px;
  right: 12px;
  display: flex;
  gap: 8px;
  z-index: 10;
}

.summary-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 16px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.summary-num {
  display: block;
  font-size: 22px;
  font-weight: 700;
  color: var(--accent);
}

.summary-label {
  font-size: 11px;
  color: var(--text-muted);
}

/* Tooltip */
.graph-tooltip {
  position: absolute;
  background: rgba(44, 36, 22, 0.92);
  color: #fff;
  padding: 10px 14px;
  border-radius: 6px;
  font-size: 13px;
  max-width: 260px;
  pointer-events: none;
  z-index: 20;
}

.graph-tooltip strong {
  display: block;
  margin-bottom: 4px;
  font-size: 13px;
}

.tt-discipline {
  display: inline-block;
  padding: 1px 6px;
  background: var(--accent);
  border-radius: 3px;
  font-size: 11px;
  margin-right: 6px;
}

.tt-stars {
  color: #ffcc00;
  font-size: 12px;
}

/* Loading & Error */
.graph-loading-overlay {
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(250, 248, 245, 0.8);
  z-index: 15;
}

.graph-error {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  z-index: 15;
}

/* Timeline */
.timeline-bar {
  position: absolute;
  bottom: 8px;
  left: 16px;
  right: 100px;
  display: flex;
  align-items: center;
  gap: 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 6px 14px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  z-index: 10;
}

.timeline-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text);
  min-width: 36px;
}

.timeline-slider {
  flex: 1;
}

/* Zoom Controls */
.zoom-controls {
  position: absolute;
  bottom: 60px;
  right: 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  z-index: 10;
}

/* ── Drawer ── */
.drawer-body {
  padding: 0 4px;
}

.drawer-meta {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.drawer-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--text);
  line-height: 1.4;
  margin-bottom: 8px;
}

.drawer-authors {
  font-size: 13px;
  color: var(--text-muted);
  margin-bottom: 4px;
}

.drawer-abstract {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.7;
}

.related-section {
  margin-top: 16px;
}

.related-heading {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 8px;
}

.related-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 0;
  border-bottom: 1px solid var(--border);
  font-size: 13px;
}

.related-title {
  color: var(--text-secondary);
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.drawer-actions {
  display: flex;
  gap: 8px;
  margin-top: 20px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
}
</style>
