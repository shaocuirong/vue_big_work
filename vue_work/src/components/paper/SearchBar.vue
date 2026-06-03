<template>
  <el-input v-model="model" :placeholder="placeholder" clearable @input="onInput">
    <template #prefix>
      <el-icon><Search /></el-icon>
    </template>
  </el-input>
</template>

<script setup>
import { ref, watch } from 'vue'
import { Search } from '@element-plus/icons-vue'

const props = defineProps({
  modelValue: String,
  placeholder: { type: String, default: '搜索论文标题或摘要...' },
})
const emit = defineEmits(['update:modelValue'])
const model = ref(props.modelValue || '')

watch(() => props.modelValue, (v) => { model.value = v })

let timer = null
function onInput() {
  clearTimeout(timer)
  timer = setTimeout(() => emit('update:modelValue', model.value), 300)
}
</script>
