<template>
  <div ref="containerRef" class="star-map-container">
    <div v-if="tooltip.visible" class="tooltip" :style="tooltipStyle">
      <strong>{{ tooltip.title }}</strong>
      <p>{{ tooltip.abstract }}</p>
      <span class="discipline-tag">{{ tooltip.discipline }}</span>
      <span class="star-rating">{{ '★'.repeat(tooltip.importance) }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, watch, onMounted, onUnmounted, computed } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'

const props = defineProps({ papers: Array })
const emit = defineEmits(['select'])

const containerRef = ref(null)
const tooltip = reactive({ visible: false, title: '', abstract: '', discipline: '', importance: 0, x: 0, y: 0 })

const disciplineColors = {
  'Computer Science': 0x409eff,
  'Physics': 0x67c23a,
  'Biology': 0x67c23a,
  'Chemistry': 0xe6a23c,
  'Mathematics': 0xe6a23c,
  'Humanities': 0x909399,
  'Engineering': 0x409eff,
}

let scene, camera, renderer, controls, nodesGroup, raycaster, mouse
let animationId

const tooltipStyle = computed(() => ({
  left: tooltip.x + 'px',
  top: tooltip.y + 'px',
}))

function initScene() {
  const container = containerRef.value
  if (!container) return

  const width = container.clientWidth
  const height = container.clientHeight

  scene = new THREE.Scene()
  scene.background = new THREE.Color(0x0a0a1a)

  camera = new THREE.PerspectiveCamera(60, width / height, 0.1, 1000)
  camera.position.set(0, 2, 12)

  renderer = new THREE.WebGLRenderer({ antialias: true })
  renderer.setSize(width, height)
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
  container.appendChild(renderer.domElement)

  const ambientLight = new THREE.AmbientLight(0x404080, 1.5)
  scene.add(ambientLight)

  const pointLight = new THREE.PointLight(0xffffff, 2, 50)
  pointLight.position.set(10, 10, 10)
  scene.add(pointLight)

  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.05
  controls.minDistance = 5
  controls.maxDistance = 20
  controls.autoRotate = true
  controls.autoRotateSpeed = 0.3

  nodesGroup = new THREE.Group()
  scene.add(nodesGroup)

  // Starfield background
  const starsGeo = new THREE.BufferGeometry()
  const starPositions = []
  for (let i = 0; i < 800; i++) {
    starPositions.push((Math.random() - 0.5) * 40)
    starPositions.push((Math.random() - 0.5) * 40)
    starPositions.push((Math.random() - 0.5) * 40)
  }
  starsGeo.setAttribute('position', new THREE.Float32BufferAttribute(starPositions, 3))
  const starsMat = new THREE.PointsMaterial({ color: 0xffffff, size: 0.03 })
  const stars = new THREE.Points(starsGeo, starsMat)
  scene.add(stars)

  raycaster = new THREE.Raycaster()
  mouse = new THREE.Vector2()

  renderer.domElement.addEventListener('mousemove', onMouseMove)
  renderer.domElement.addEventListener('click', onClick)

  window.addEventListener('resize', onResize)
}

function createNodes() {
  while (nodesGroup.children.length > 0) {
    const child = nodesGroup.children[0]
    if (child.geometry) child.geometry.dispose()
    if (child.material) child.material.dispose()
    nodesGroup.remove(child)
  }

  if (!props.papers.length) return

  const count = props.papers.length
  const phi = Math.PI * (3 - Math.sqrt(5))

  props.papers.forEach((paper, i) => {
    const y = 1 - (i / (count - 1)) * 2
    const radius = Math.sqrt(1 - y * y)
    const theta = phi * i
    const x = Math.cos(theta) * radius * 6
    const z = Math.sin(theta) * radius * 6

    const size = 0.15 + paper.importance * 0.08
    const color = disciplineColors[paper.discipline] || 0xffffff

    const geo = new THREE.SphereGeometry(size, 16, 16)
    const mat = new THREE.MeshStandardMaterial({
      color,
      roughness: 0.3,
      metalness: 0.1,
      emissive: color,
      emissiveIntensity: 0.3,
    })
    const mesh = new THREE.Mesh(geo, mat)
    mesh.position.set(x, y * 5, z)
    mesh.userData = paper
    nodesGroup.add(mesh)

    // Glow ring
    const ringGeo = new THREE.TorusGeometry(size * 1.3, 0.02, 8, 24)
    const ringMat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.4 })
    const ring = new THREE.Mesh(ringGeo, ringMat)
    ring.position.copy(mesh.position)
    ring.rotation.x = Math.random() * Math.PI
    ring.rotation.y = Math.random() * Math.PI
    ring.userData = { isRing: true, parentIndex: i }
    nodesGroup.add(ring)
  })
}

function onMouseMove(event) {
  mouse.x = (event.offsetX / containerRef.value.clientWidth) * 2 - 1
  mouse.y = -(event.offsetY / containerRef.value.clientHeight) * 2 + 1

  raycaster.setFromCamera(mouse, camera)
  const intersects = raycaster.intersectObjects(nodesGroup.children.filter(c => c.userData && !c.userData.isRing))

  if (intersects.length > 0) {
    const obj = intersects[0].object
    const paper = obj.userData
    tooltip.title = paper.title
    tooltip.abstract = (paper.abstract || '').slice(0, 100) + '...'
    tooltip.discipline = paper.discipline
    tooltip.importance = paper.importance
    tooltip.x = event.offsetX + 15
    tooltip.y = event.offsetY - 10
    tooltip.visible = true
    document.body.style.cursor = 'pointer'
  } else {
    tooltip.visible = false
    document.body.style.cursor = 'default'
  }
}

function onClick(event) {
  mouse.x = (event.offsetX / containerRef.value.clientWidth) * 2 - 1
  mouse.y = -(event.offsetY / containerRef.value.clientHeight) * 2 + 1

  raycaster.setFromCamera(mouse, camera)
  const intersects = raycaster.intersectObjects(nodesGroup.children.filter(c => c.userData && !c.userData.isRing))

  if (intersects.length > 0) {
    emit('select', intersects[0].object.userData)
  }
}

function animate() {
  animationId = requestAnimationFrame(animate)
  controls.update()

  // Animate rings
  nodesGroup.children.forEach(child => {
    if (child.userData && child.userData.isRing) {
      child.rotation.x += 0.005
      child.rotation.y += 0.005
    }
  })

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

watch(() => props.papers, () => {
  if (props.papers.length > 0 && scene) createNodes()
}, { deep: true })

onMounted(() => {
  initScene()
  createNodes()
  animate()
})

onUnmounted(() => {
  cancelAnimationFrame(animationId)
  window.removeEventListener('resize', onResize)
  if (renderer) {
    renderer.domElement.removeEventListener('mousemove', onMouseMove)
    renderer.domElement.removeEventListener('click', onClick)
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
.star-map-container {
  flex: 1;
  position: relative;
  min-height: 400px;
  border-radius: 8px;
  overflow: hidden;
}
.tooltip {
  position: absolute;
  background: rgba(0, 0, 0, 0.85);
  color: #fff;
  padding: 10px 14px;
  border-radius: 6px;
  font-size: 13px;
  max-width: 280px;
  pointer-events: none;
  z-index: 10;
}
.tooltip strong {
  display: block;
  margin-bottom: 4px;
}
.tooltip p {
  margin: 4px 0;
  font-size: 12px;
  color: #ccc;
}
.discipline-tag {
  display: inline-block;
  padding: 1px 6px;
  background: #409eff;
  border-radius: 3px;
  font-size: 11px;
}
.star-rating {
  color: #ffcc00;
  font-size: 12px;
  margin-left: 6px;
}
</style>
