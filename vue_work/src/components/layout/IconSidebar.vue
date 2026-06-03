<template>
  <nav class="icon-sidebar">
    <div class="nav-items">
      <router-link
        v-for="item in navItems"
        :key="item.path"
        :to="item.path"
        custom
        v-slot="{ navigate, isActive }"
      >
        <el-tooltip :content="item.name" placement="right" :show-after="400">
          <div
            class="nav-item"
            :class="{ active: isActive }"
            @click="navigate"
          >
            <el-badge
              v-if="item.path === '/' && wsStore.unreadCount > 0"
              :value="wsStore.unreadCount"
              :max="99"
              class="nav-badge"
            >
              <el-icon :size="20">
                <component :is="item.icon" />
              </el-icon>
            </el-badge>
            <el-icon v-else :size="20">
              <component :is="item.icon" />
            </el-icon>
          </div>
        </el-tooltip>
      </router-link>
    </div>

    <!-- Bottom WebSocket status indicator -->
    <div class="sidebar-footer">
      <el-tooltip :content="wsStore.connected ? '实时连接已建立' : '未连接'" placement="right">
        <div class="ws-status-dot" :class="{ connected: wsStore.connected }"></div>
      </el-tooltip>
    </div>
  </nav>
</template>

<script setup>
import { useWebSocketStore } from '@/stores/websocket'
import {
  Grid,
  Document,
  Connection,
  DataAnalysis,
  User,
  Plus,
  Key,
} from '@element-plus/icons-vue'

const wsStore = useWebSocketStore()

const navItems = [
  { name: '首页', path: '/', icon: Grid },
  { name: '论文广场', path: '/papers', icon: Document },
  { name: '学科基础', path: '/knowledge', icon: Connection },
  { name: '数据统计', path: '/stats', icon: DataAnalysis },
  { name: '个人知识库', path: '/mylib', icon: User },
  { name: '提交论文', path: '/papers/new', icon: Plus },
  { name: '登录', path: '/login', icon: Key },
]
</script>

<style scoped>
.icon-sidebar {
  width: var(--sidebar-width);
  height: 100%;
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 12px;
  flex-shrink: 0;
  justify-content: space-between;
}

.nav-items {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.nav-item {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  cursor: pointer;
  color: var(--text-muted);
  transition: color 0.2s, background 0.2s;
  position: relative;
}

.nav-item:hover {
  color: var(--accent);
  background: var(--tag-bg);
}

.nav-item.active {
  color: var(--accent);
  border-left: 3px solid var(--accent);
  border-radius: 0;
}

.nav-badge :deep(.el-badge__content) {
  transform: translate(40%, -40%);
}

.sidebar-footer {
  padding-bottom: 16px;
}

.ws-status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #c0c4cc;
  transition: background 0.3s;
}

.ws-status-dot.connected {
  background: var(--accent-light);
  box-shadow: 0 0 6px rgba(91, 140, 90, 0.5);
}
</style>
