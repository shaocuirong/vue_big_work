<template>
  <el-result icon="error" :title="title" :sub-title="message">
    <template #extra>
      <el-button type="primary" @click="$emit('retry')">重试</el-button>
    </template>
  </el-result>
</template>

<script setup>
defineProps({
  title: { type: String, default: '加载失败' },
  message: { type: String, default: '' },
})
defineEmits(['retry'])
</script>
