<template>
  <el-header class="app-header">
    <h2 class="logo">知识星图</h2>
    <el-breadcrumb separator="/">
      <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
      <el-breadcrumb-item v-if="currentTitle">{{ currentTitle }}</el-breadcrumb-item>
    </el-breadcrumb>
    <div class="header-right">
      <el-badge :value="wsStore.unreadCount" :hidden="wsStore.unreadCount === 0" :max="99">
        <el-icon :size="22"><Bell /></el-icon>
      </el-badge>
      <el-tag v-if="wsStore.connected" type="success" size="small">实时连接</el-tag>
      <el-tag v-else type="info" size="small">未连接</el-tag>
    </div>
  </el-header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useWebSocketStore } from '@/stores/websocket'
import { Bell } from '@element-plus/icons-vue'
import { useWebSocket } from '@/composables/useWebSocket'

const route = useRoute()
const wsStore = useWebSocketStore()
useWebSocket()

const currentTitle = computed(() => route.meta.title || '')
</script>

<style scoped>
.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  padding: 0 20px;
}
.logo {
  font-size: 18px;
  color: var(--primary-color);
  white-space: nowrap;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
</style>
