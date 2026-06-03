<template>
  <div class="paper-form">
    <div class="form-wrapper">
      <h2 class="form-title">{{ isEdit ? '编辑论文' : '提交论文' }}</h2>

      <el-card shadow="never" class="form-card">
        <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
          <el-form-item label="标题" prop="title">
            <el-input v-model="form.title" placeholder="请输入论文标题" />
          </el-form-item>

          <el-form-item label="作者" prop="authors">
            <el-input v-model="form.authors" placeholder="多个作者用逗号分隔" />
          </el-form-item>

          <el-form-item label="学科分类" prop="discipline">
            <el-select v-model="form.discipline" placeholder="请选择学科" class="full-width">
              <el-option v-for="d in disciplines" :key="d" :label="d" :value="d" />
            </el-select>
          </el-form-item>

          <el-form-item label="发表年份" prop="year">
            <el-input-number v-model="form.year" :min="1900" :max="2026" controls-position="right" class="full-width" />
          </el-form-item>

          <el-form-item label="重要程度">
            <el-rate v-model="form.importance" show-score text-color="#ff9900" />
          </el-form-item>

          <el-form-item label="关键词" prop="keywords">
            <el-input v-model="form.keywords" placeholder="多个关键词用逗号分隔" />
          </el-form-item>

          <el-form-item label="摘要" prop="abstract">
            <el-input
              v-model="form.abstract"
              type="textarea"
              :rows="5"
              placeholder="请输入论文摘要"
              resize="none"
            />
          </el-form-item>

          <el-form-item label="原文链接">
            <el-input v-model="form.link" placeholder="论文链接或DOI" />
          </el-form-item>

          <el-form-item>
            <div class="form-actions">
              <el-button type="primary" @click="submit" :loading="submitting" size="large">
                {{ isEdit ? '保存修改' : '提交论文' }}
              </el-button>
              <el-button @click="$router.back()" size="large">取消</el-button>
            </div>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { usePaperStore } from '@/stores/paper'
import eventBus from '@/eventBus'

const route = useRoute()
const router = useRouter()
const paperStore = usePaperStore()

const isEdit = route.name === 'PaperEdit'
const formRef = ref(null)
const submitting = ref(false)

const disciplines = [
  'Mathematics', 'Physics', 'Computer Science',
  'Biology', 'Chemistry', 'Humanities', 'Engineering',
]

const form = reactive({
  title: '',
  authors: '',
  discipline: '',
  year: new Date().getFullYear(),
  importance: 3,
  keywords: '',
  abstract: '',
  link: '',
})

const rules = {
  title: [{ required: true, message: '请输入论文标题', trigger: 'blur' }],
  authors: [{ required: true, message: '请输入作者', trigger: 'blur' }],
  discipline: [{ required: true, message: '请选择学科', trigger: 'change' }],
  year: [{ required: true, message: '请输入发表年份', trigger: 'blur' }],
}

onMounted(async () => {
  if (isEdit) {
    await paperStore.fetchPaper(route.params.id)
    const p = paperStore.currentPaper
    if (p) {
      Object.keys(form).forEach(k => {
        if (p[k] !== undefined && p[k] !== null) form[k] = p[k]
      })
    }
  }
})

async function submit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (isEdit) {
      await paperStore.update(route.params.id, { ...form })
      ElMessage.success('论文已更新')
      eventBus.emit('paper:updated')
      router.push(`/papers/${route.params.id}`)
    } else {
      const paper = await paperStore.create({ ...form })
      ElMessage.success('论文已提交')
      eventBus.emit('paper:created', paper)
      router.push('/papers')
    }
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.paper-form {
  display: flex;
  justify-content: center;
  padding-top: 16px;
}

.form-wrapper {
  width: 100%;
  max-width: 640px;
}

.form-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text);
  margin-bottom: 20px;
}

.form-card {
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 8px;
}

.full-width {
  width: 100%;
}

.form-actions {
  display: flex;
  gap: 12px;
  padding-top: 8px;
}
</style>
