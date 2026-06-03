<template>
  <div class="home-page">
    <!-- Left Filter Panel -->
    <aside class="filter-panel">
      <h3 class="filter-title">筛选条件</h3>
      <div class="filter-section">
        <label class="filter-section-label">学科分类</label>
        <div class="discipline-list">
          <el-checkbox v-for="d in disciplines" :key="d.value" :model-value="activeDisciplines" :label="d.value" :value="d.value" @change="onDisciplineChange(d.value)">
            <span class="discipline-dot" :style="{ background: d.color }"></span>
            {{ d.label }}
          </el-checkbox>
        </div>
      </div>
      <div class="filter-section">
        <label class="filter-section-label">年份范围</label>
        <div class="year-row">
          <el-input-number v-model="filterYearFrom" :min="1900" :max="2026" placeholder="起始" size="small" controls-position="right" class="year-input" />
          <span class="year-sep">—</span>
          <el-input-number v-model="filterYearTo" :min="1900" :max="2026" placeholder="结束" size="small" controls-position="right" class="year-input" />
        </div>
      </div>
      <div class="filter-section">
        <label class="filter-section-label">关联类型</label>
        <div class="relation-list">
          <el-checkbox v-for="r in relationTypes" :key="r.value" :model-value="activeRelations" :label="r.value" :value="r.value" @change="onRelationChange(r.value)">
            <span class="relation-preview" :class="r.cssClass"></span>
            {{ r.label }}
          </el-checkbox>
        </div>
      </div>
      <div class="filter-section">
        <label class="filter-section-label">重要程度 ≥ {{ filterImportance }} 星</label>
        <el-slider v-model="filterImportance" :min="0" :max="5" :step="1" show-stops :marks="importanceMarks" />
      </div>
      <el-button type="primary" class="apply-btn" @click="applyFilters" :loading="loading">应用筛选</el-button>
    </aside>

    <!-- Main Canvas Area -->
    <section class="graph-area" ref="graphArea">
      <div class="summary-cards">
        <div class="summary-card">
          <span class="summary-num">{{ nodes.length }}</span>
          <span class="summary-label">节点</span>
        </div>
        <div class="summary-card">
          <span class="summary-num">{{ visibleLinks.length }}</span>
          <span class="summary-label">关联</span>
        </div>
      </div>

      <canvas ref="canvasRef" class="graph-canvas" @mousedown="onMouseDown" @mousemove="onMouseMove" @mouseup="onMouseUp" @wheel="onWheel"></canvas>

      <div v-if="tooltip.visible" class="graph-tooltip" :style="tooltipStyle">
        <strong>{{ tooltip.title }}</strong>
        <span class="tt-discipline">{{ tooltip.discipline }}</span>
        <span class="tt-stars">{{ '★'.repeat(tooltip.importance) }}{{ '☆'.repeat(5 - tooltip.importance) }}</span>
      </div>

      <div v-if="loading" class="graph-loading-overlay">
        <LoadingSpinner text="加载图谱数据..." />
      </div>

      <ErrorDisplay v-if="error" :message="error" @retry="applyFilters" class="graph-error" />

      <div class="zoom-controls">
        <el-button size="small" circle @click="zoomIn"><el-icon><ZoomIn /></el-icon></el-button>
        <el-button size="small" circle @click="zoomOut"><el-icon><ZoomOut /></el-icon></el-button>
        <el-button size="small" circle @click="resetView"><el-icon><RefreshRight /></el-icon></el-button>
      </div>
    </section>

    <!-- Right Detail Drawer -->
    <el-drawer v-model="drawerVisible" title="论文详情" direction="rtl" size="400px">
      <template v-if="selectedNode">
        <div class="drawer-body">
          <div class="drawer-meta">
            <el-tag :style="getDisciplineTagStyle(selectedNode.discipline)" size="small">{{ selectedNode.discipline }}</el-tag>
            <el-rate :model-value="selectedNode.importance" disabled size="small" show-score text-color="#ff9900" />
          </div>
          <h3 class="drawer-title">{{ selectedNode.title }}</h3>
          <p class="drawer-authors">{{ selectedNode.authors }} &middot; {{ selectedNode.year }}</p>
          <el-divider />
          <p class="drawer-abstract">{{ selectedNode.abstract || '暂无摘要' }}</p>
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
          <el-button :type="isDrawerBookmarked ? 'warning' : 'default'" @click="toggleDrawerBookmark">{{ isDrawerBookmarked ? '已收藏' : '收藏' }}</el-button>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { getGraphRelations } from '@/api/graph'
import { usePersonalStore } from '@/stores/personal'
import LoadingSpinner from '@/components/common/LoadingSpinner.vue'
import ErrorDisplay from '@/components/common/ErrorDisplay.vue'
import { ZoomIn, ZoomOut, RefreshRight } from '@element-plus/icons-vue'

const router = useRouter()
const personalStore = usePersonalStore()

// Filters
const disciplines = [
  { value: 'Computer Science', label: 'CS', color: '#43a047' },
  { value: 'Physics', label: 'Physics', color: '#1e88e5' },
  { value: 'Mathematics', label: 'Math', color: '#8e24aa' },
  { value: 'Biology', label: 'Biology', color: '#e53935' },
  { value: 'Chemistry', label: 'Chemistry', color: '#fb8c00' },
  { value: 'Humanities', label: 'Humanities', color: '#3949ab' },
  { value: 'Engineering', label: 'Engineering', color: '#00897b' },
]
const relationTypes = [
  { value: 'citation', label: '引用', cssClass: 'rel-solid' },
  { value: 'co_citation', label: '共引', cssClass: 'rel-dashed' },
  { value: 'shared_keywords', label: '同关键词', cssClass: 'rel-dotted' },
]
const activeDisciplines = ref(disciplines.map(d => d.value))
const filterYearFrom = ref(null)
const filterYearTo = ref(null)
const activeRelations = ref(relationTypes.map(r => r.value))
const filterImportance = ref(0)
const importanceMarks = { 0: '全部', 1: '★', 2: '★★', 3: '★★★', 4: '★★★★', 5: '★★★★★' }

const disciplineColorMap = {
  'Computer Science': '#43a047', 'Physics': '#1e88e5', 'Mathematics': '#8e24aa',
  'Biology': '#e53935', 'Chemistry': '#fb8c00', 'Humanities': '#3949ab', 'Engineering': '#00897b',
}
const disciplineTagStyles = {
  'Computer Science': { background: '#e8f5e9', borderColor: '#a5d6a7', color: '#2e7d32' },
  'Physics': { background: '#e3f2fd', borderColor: '#90caf9', color: '#1565c0' },
  'Mathematics': { background: '#f3e5f5', borderColor: '#ce93d8', color: '#6a1b9a' },
  'Biology': { background: '#fce4ec', borderColor: '#ef9a9a', color: '#c62828' },
  'Chemistry': { background: '#fff3e0', borderColor: '#ffcc80', color: '#e65100' },
  'Humanities': { background: '#e8eaf6', borderColor: '#9fa8da', color: '#283593' },
  'Engineering': { background: '#e0f2f1', borderColor: '#80cbc4', color: '#00695c' },
}
function getDisciplineTagStyle(discipline) { return disciplineTagStyles[discipline] || {} }

// Data
const nodes = ref([])
const links = ref([])
const loading = ref(false)
const error = ref(null)

// Canvas
const canvasRef = ref(null)
const graphArea = ref(null)
let ctx = null
let animationId = null
let viewScale = 1, viewOffsetX = 0, viewOffsetY = 0

// Simulation state
const simNodes = ref([])
const simLinks = ref([])

// Interaction
const tooltip = reactive({ visible: false, title: '', discipline: '', importance: 0, x: 0, y: 0 })
const tooltipStyle = computed(() => ({ left: tooltip.x + 'px', top: tooltip.y + 'px' }))
let hoveredNode = null
let draggingNode = null
let mouseDown = false
let mouseX = 0, mouseY = 0

// Drawer
const drawerVisible = ref(false)
const selectedNode = ref(null)
const relatedPapers = computed(() => {
  if (!selectedNode.value) return []
  const connectedLinks = simLinks.value.filter(l => l.source.id === selectedNode.value.id || l.target.id === selectedNode.value.id)
  return connectedLinks.map(l => {
    const other = l.source.id === selectedNode.value.id ? l.target : l.source
    const labels = { citation: '引用', co_citation: '共引', shared_keywords: '同关键词', shared_authors: '同作者' }
    return { ...other, relationLabel: labels[l.type] || l.type }
  })
})
const isDrawerBookmarked = computed(() => selectedNode.value && personalStore.isBookmarked(selectedNode.value.id))

// API
async function applyFilters() {
  loading.value = true
  error.value = null
  try {
    const params = {}
    if (activeDisciplines.value.length && activeDisciplines.value.length < disciplines.length) {
      params.discipline = activeDisciplines.value.join(',')
    }
    if (filterYearFrom.value) params.year_from = filterYearFrom.value
    if (filterYearTo.value) params.year_to = filterYearTo.value
    if (filterImportance.value > 0) params.importance_min = filterImportance.value
    if (activeRelations.value.length && activeRelations.value.length < relationTypes.length) {
      params.relation_types = activeRelations.value.join(',')
    }
    const data = await getGraphRelations(params)
    nodes.value = data.nodes || []
    links.value = data.links || []
    initSimulation()
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

// Force simulation
function initSimulation() {
  const area = graphArea.value
  const w = area ? area.clientWidth - 40 : 700
  const h = area ? area.clientHeight - 60 : 500

  const nodeMap = {}
  simNodes.value = nodes.value.map(n => {
    const obj = {
      id: n.id, title: n.title, discipline: n.discipline, importance: n.importance,
      year: n.year, keywords: n.keywords, authors: n.authors, abstract: n.abstract,
      x: Math.random() * w * 0.8 + w * 0.1, y: Math.random() * h * 0.8 + h * 0.1,
      vx: 0, vy: 0, radius: 16 + n.importance * 5,
    }
    nodeMap[n.id] = obj
    return obj
  })

  simLinks.value = links.value.map(l => {
    const source = nodeMap[l.source]
    const target = nodeMap[l.target]
    if (!source || !target) return null
    return { source, target, type: l.type, strength: l.strength || 1 }
  }).filter(Boolean)

  selectedNode.value = null
  drawerVisible.value = false
  viewScale = 1
  viewOffsetX = 0
  viewOffsetY = 0
}

// Simulation tick
const CENTER_X_FACTOR = 0.5, CENTER_Y_FACTOR = 0.5
const REPULSION = 3000, ATTRACTION = 0.005, DAMPING = 0.85

function tick() {
  const area = graphArea.value
  if (!area) return
  const w = area.clientWidth, h = area.clientHeight

  // Forces
  for (const node of simNodes.value) {
    if (node === draggingNode) continue
    // Repulsion between all nodes
    for (const other of simNodes.value) {
      if (node === other) continue
      const dx = node.x - other.x, dy = node.y - other.y
      const dist = Math.max(Math.sqrt(dx * dx + dy * dy), 1)
      const force = REPULSION / (dist * dist)
      node.vx += (dx / dist) * force
      node.vy += (dy / dist) * force
    }
    // Center gravity
    node.vx += (w * CENTER_X_FACTOR - node.x) * ATTRACTION
    node.vy += (h * CENTER_Y_FACTOR - node.y) * ATTRACTION
    // Damping
    node.vx *= DAMPING
    node.vy *= DAMPING
    // Update position
    node.x += node.vx
    node.y += node.vy
    // Keep in bounds
    node.x = Math.max(node.radius, Math.min(w - node.radius, node.x))
    node.y = Math.max(node.radius, Math.min(h - node.radius, node.y))
  }

  // Link forces
  for (const link of simLinks.value) {
    const dx = link.target.x - link.source.x, dy = link.target.y - link.source.y
    const dist = Math.max(Math.sqrt(dx * dx + dy * dy), 1)
    const targetDist = 80 + link.strength * 10
    const force = (dist - targetDist) * 0.01
    const fx = (dx / dist) * force, fy = (dy / dist) * force
    if (link.source !== draggingNode) { link.source.vx += fx; link.source.vy += fy }
    if (link.target !== draggingNode) { link.target.vx -= fx; link.target.vy -= fy }
  }
}

// Canvas rendering
function draw() {
  const canvas = canvasRef.value
  const area = graphArea.value
  if (!canvas || !area || !ctx) return
  const w = area.clientWidth, h = area.clientHeight
  canvas.width = w * devicePixelRatio
  canvas.height = h * devicePixelRatio
  canvas.style.width = w + 'px'
  canvas.style.height = h + 'px'
  ctx.setTransform(1, 0, 0, 1, 0, 0)
  ctx.scale(devicePixelRatio, devicePixelRatio)

  // Background
  ctx.fillStyle = '#faf8f5'
  ctx.fillRect(0, 0, w, h)

  ctx.save()
  ctx.translate(viewOffsetX + w / 2, viewOffsetY + h / 2)
  ctx.scale(viewScale, viewScale)
  ctx.translate(-w / 2, -h / 2)

  // Draw links
  const relationStyles = {
    citation: { color: '#3d6b4f', dash: [], width: 1.8 },
    co_citation: { color: '#e6a23c', dash: [6, 4], width: 1.4 },
    shared_keywords: { color: '#8c7a5a', dash: [3, 4], width: 1.2 },
    shared_authors: { color: '#6b5f4a', dash: [8, 4, 2, 4], width: 1 },
  }
  for (const link of simLinks.value) {
    const style = relationStyles[link.type] || relationStyles.shared_keywords
    ctx.beginPath()
    ctx.setLineDash(style.dash)
    ctx.strokeStyle = style.color
    ctx.lineWidth = style.width
    const hovered = hoveredNode && (link.source === hoveredNode || link.target === hoveredNode)
    if (hovered) {
      ctx.strokeStyle = style.color
      ctx.lineWidth = style.width + 1.5
      ctx.globalAlpha = 0.9
    } else {
      ctx.globalAlpha = 0.35
    }
    ctx.moveTo(link.source.x, link.source.y)
    ctx.lineTo(link.target.x, link.target.y)
    ctx.stroke()

    // Draw relation label at midpoint if related to hovered
    if (hovered) {
      const mx = (link.source.x + link.target.x) / 2
      const my = (link.source.y + link.target.y) / 2
      ctx.setLineDash([])
      ctx.fillStyle = style.color
      ctx.font = '10px sans-serif'
      ctx.globalAlpha = 0.8
      const labelMap = { citation: '引用', co_citation: '共引', shared_keywords: '同关键词', shared_authors: '同作者' }
      ctx.fillText(labelMap[link.type] || link.type, mx - 12, my - 6)
    }
  }
  ctx.setLineDash([])
  ctx.globalAlpha = 1

  // Draw nodes
  for (const node of simNodes.value) {
    const isHovered = node === hoveredNode
    const color = disciplineColorMap[node.discipline] || '#8c7a5a'
    const r = isHovered ? node.radius + 3 : node.radius
    const alpha = hoveredNode && !isHovered ? 0.25 : 1

    ctx.globalAlpha = alpha

    // Glow on hover
    if (isHovered) {
      ctx.beginPath()
      ctx.arc(node.x, node.y, r + 6, 0, Math.PI * 2)
      ctx.fillStyle = color + '30'
      ctx.fill()
    }

    // Node circle
    const grad = ctx.createRadialGradient(node.x - r * 0.3, node.y - r * 0.3, r * 0.1, node.x, node.y, r)
    grad.addColorStop(0, color)
    grad.addColorStop(1, color + '99')
    ctx.beginPath()
    ctx.arc(node.x, node.y, r, 0, Math.PI * 2)
    ctx.fillStyle = grad
    ctx.fill()
    ctx.strokeStyle = '#fff'
    ctx.lineWidth = 2
    ctx.stroke()

    // Label
    if (r > 20 || isHovered) {
      ctx.fillStyle = '#fff'
      ctx.font = (isHovered ? 'bold ' : '') + Math.max(9, r * 0.32) + 'px sans-serif'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      const label = node.title.length > 8 ? node.title.slice(0, 8) + '…' : node.title
      ctx.fillText(label, node.x, node.y)
    }
  }
  ctx.globalAlpha = 1
  ctx.restore()

  // Legend bottom-right
  ctx.fillStyle = '#fff'
  ctx.fillRect(w - 170, h - 50, 158, 42)
  ctx.strokeStyle = '#e8e4dc'
  ctx.lineWidth = 1
  ctx.strokeRect(w - 170, h - 50, 158, 42)
  ctx.font = '10px sans-serif'
  ctx.fillStyle = '#3d6b4f'; ctx.fillText('━━ 引用', w - 160, h - 32)
  ctx.fillStyle = '#e6a23c'; ctx.fillText('╌╌ 共引', w - 100, h - 32)
  ctx.fillStyle = '#8c7a5a'; ctx.fillText('··· 同关键词', w - 160, h - 16)
}

function animate() {
  tick()
  draw()
  animationId = requestAnimationFrame(animate)
}

// Mouse events
function screenToWorld(sx, sy) {
  const area = graphArea.value
  if (!area) return { x: sx, y: sy }
  const w = area.clientWidth, h = area.clientHeight
  return {
    x: (sx - viewOffsetX - w / 2) / viewScale + w / 2,
    y: (sy - viewOffsetY - h / 2) / viewScale + h / 2,
  }
}

function findNode(sx, sy) {
  const { x, y } = screenToWorld(sx, sy)
  for (let i = simNodes.value.length - 1; i >= 0; i--) {
    const node = simNodes.value[i]
    const dx = x - node.x, dy = y - node.y
    if (Math.sqrt(dx * dx + dy * dy) < node.radius + 4) return node
  }
  return null
}

function onMouseDown(e) {
  const rect = canvasRef.value.getBoundingClientRect()
  mouseX = e.clientX - rect.left
  mouseY = e.clientY - rect.top
  mouseDown = true
  const node = findNode(mouseX, mouseY)
  if (node) {
    draggingNode = node
    canvasRef.value.style.cursor = 'grabbing'
  }
}

function onMouseMove(e) {
  const rect = canvasRef.value.getBoundingClientRect()
  const sx = e.clientX - rect.left, sy = e.clientY - rect.top

  if (draggingNode) {
    const { x, y } = screenToWorld(sx, sy)
    draggingNode.x = x
    draggingNode.y = y
    mouseX = sx
    mouseY = sy
    return
  }

  const node = findNode(sx, sy)
  if (node !== hoveredNode) {
    hoveredNode = node
    canvasRef.value.style.cursor = node ? 'pointer' : 'default'
  }

  if (node) {
    tooltip.title = node.title
    tooltip.discipline = node.discipline
    tooltip.importance = node.importance
    tooltip.x = sx + 15
    tooltip.y = sy - 10
    tooltip.visible = true
  } else {
    tooltip.visible = false
  }
  mouseX = sx
  mouseY = sy
}

function onMouseUp(e) {
  if (draggingNode) {
    canvasRef.value.style.cursor = hoveredNode ? 'pointer' : 'default'
    draggingNode = null
  } else {
    const rect = canvasRef.value.getBoundingClientRect()
    const sx = e.clientX - rect.left, sy = e.clientY - rect.top
    const node = findNode(sx, sy)
    if (node) {
      selectedNode.value = node
      drawerVisible.value = true
    }
  }
  mouseDown = false
}

function onWheel(e) {
  e.preventDefault()
  const delta = e.deltaY > 0 ? 0.9 : 1.1
  viewScale = Math.max(0.2, Math.min(3, viewScale * delta))
}

// Controls
function zoomIn() { viewScale = Math.min(3, viewScale * 1.2) }
function zoomOut() { viewScale = Math.max(0.2, viewScale * 0.8) }
function resetView() { viewScale = 1; viewOffsetX = 0; viewOffsetY = 0 }

// Drawer actions
function goDetail() {
  if (selectedNode.value) {
    router.push(`/papers/${selectedNode.value.id}`)
  }
}
async function toggleDrawerBookmark() {
  if (selectedNode.value) {
    await personalStore.toggleBookmark({ id: selectedNode.value.id, ...selectedNode.value })
  }
}

// Filter actions
function onDisciplineChange(val) {
  const idx = activeDisciplines.value.indexOf(val)
  if (idx >= 0) activeDisciplines.value.splice(idx, 1)
  else activeDisciplines.value.push(val)
}
function onRelationChange(val) {
  const idx = activeRelations.value.indexOf(val)
  if (idx >= 0) activeRelations.value.splice(idx, 1)
  else activeRelations.value.push(val)
}

const visibleLinks = computed(() => {
  if (!hoveredNode) return simLinks.value
  return simLinks.value.filter(l => l.source === hoveredNode || l.target === hoveredNode)
})

// Init
onMounted(async () => {
  await nextTick()
  const canvas = canvasRef.value
  if (canvas) ctx = canvas.getContext('2d')
  await applyFilters()
  animate()
})

onUnmounted(() => {
  if (animationId) cancelAnimationFrame(animationId)
})
</script>

<style scoped>
.home-page { display: flex; height: calc(100vh - 48px); gap: 0; }
.filter-panel {
  width: 200px; background: var(--surface); border-right: 1px solid var(--border);
  padding: 16px; overflow-y: auto; flex-shrink: 0; display: flex; flex-direction: column; gap: 6px;
}
.filter-title { font-size: 14px; font-weight: 700; color: var(--text); margin-bottom: 4px; }
.filter-section { margin-bottom: 2px; }
.filter-section-label { font-size: 11px; color: var(--text-secondary); font-weight: 600; display: block; margin-bottom: 4px; }
.discipline-list, .relation-list { display: flex; flex-direction: column; gap: 3px; }
.discipline-list :deep(.el-checkbox) { font-size: 11px; margin-right: 0; }
.discipline-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 4px; vertical-align: middle; }
.relation-list :deep(.el-checkbox) { font-size: 11px; margin-right: 0; }
.relation-preview { display: inline-block; width: 18px; height: 2px; vertical-align: middle; margin-right: 4px; }
.rel-solid { background: #3d6b4f; }
.rel-dashed { background: transparent; border-top: 2px dashed #e6a23c; }
.rel-dotted { background: transparent; border-top: 2px dotted #8c7a5a; }
.year-row { display: flex; align-items: center; gap: 6px; }
.year-input { width: 80px; }
.year-sep { font-size: 11px; color: var(--text-muted); }
.apply-btn { margin-top: auto; width: 100%; background: var(--accent); border-color: var(--accent); }

.graph-area { flex: 1; position: relative; overflow: hidden; background: #faf8f5; }
.graph-canvas { width: 100%; height: 100%; display: block; }
.summary-cards { position: absolute; top: 12px; right: 12px; display: flex; gap: 8px; z-index: 5; }
.summary-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 6px 14px; text-align: center; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }
.summary-num { font-size: 18px; font-weight: 700; color: var(--accent); display: block; }
.summary-label { font-size: 10px; color: var(--text-muted); }
.graph-tooltip {
  position: absolute; background: var(--surface); border: 1px solid var(--border);
  border-radius: 8px; padding: 8px 12px; font-size: 12px; z-index: 10; pointer-events: none; box-shadow: 0 4px 12px rgba(0,0,0,0.06);
}
.graph-tooltip strong { display: block; color: var(--text); margin-bottom: 2px; }
.tt-discipline { font-size: 10px; color: var(--text-muted); margin-right: 6px; }
.tt-stars { font-size: 10px; color: #e6a23c; }
.graph-loading-overlay, .graph-error { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); z-index: 5; }
.zoom-controls { position: absolute; bottom: 12px; right: 12px; display: flex; gap: 4px; z-index: 5; }
.zoom-controls .el-button { background: var(--surface); border-color: var(--border); color: var(--text-secondary); box-shadow: 0 1px 3px rgba(0,0,0,0.04); }

.drawer-body { padding: 0 4px; }
.drawer-meta { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.drawer-title { font-size: 18px; font-weight: 700; color: var(--text); margin-bottom: 4px; line-height: 1.3; }
.drawer-authors { font-size: 13px; color: var(--text-secondary); margin-bottom: 4px; }
.drawer-abstract { font-size: 13px; color: var(--text-secondary); line-height: 1.7; }
.related-section { margin-top: 16px; }
.related-heading { font-size: 14px; color: var(--text); margin-bottom: 8px; }
.related-item { display: flex; gap: 8px; margin-bottom: 6px; align-items: center; }
.related-title { font-size: 12px; color: var(--text-secondary); }
.drawer-actions { display: flex; gap: 8px; padding-top: 16px; margin-top: 16px; border-top: 1px solid var(--border); }
</style>
