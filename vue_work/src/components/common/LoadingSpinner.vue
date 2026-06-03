<template>
  <div class="loading-wrapper">
    <el-icon class="is-loading" :size="32"><Loading /></el-icon>
    <p>{{ text }}</p>
  </div>
</template>

<script setup>
import { Loading } from '@element-plus/icons-vue'
defineProps({ text: { type: String, default: '加载中...' } })
</script>

<style scoped>
.loading-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px;
  color: #999;
}
</style>
