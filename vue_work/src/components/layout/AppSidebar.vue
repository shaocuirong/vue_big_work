<template>
  <el-aside class="app-sidebar">
    <el-menu
      :default-active="activeMenu"
      router
      background-color="#1d1e2c"
      text-color="#bfcbd9"
      active-text-color="#409eff"
    >
      <el-menu-item index="/">
        <el-icon><HomeFilled /></el-icon>
        <span>知识星图</span>
      </el-menu-item>
      <el-menu-item index="/papers">
        <el-icon><Document /></el-icon>
        <span>论文广场</span>
      </el-menu-item>
      <el-menu-item index="/papers/new">
        <el-icon><Plus /></el-icon>
        <span>提交论文</span>
      </el-menu-item>
      <el-menu-item index="/knowledge">
        <el-icon><Connection /></el-icon>
        <span>学科基础</span>
      </el-menu-item>
      <el-menu-item index="/stats">
        <el-icon><DataAnalysis /></el-icon>
        <span>数据统计</span>
      </el-menu-item>
      <el-menu-item index="/mylib">
        <el-icon><User /></el-icon>
        <span>个人知识库</span>
      </el-menu-item>
    </el-menu>
  </el-aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const activeMenu = computed(() => {
  if (route.path === '/' || route.path.startsWith('/papers')) {
    return route.name === 'PaperCreate' ? '/papers/new' : route.name === 'PaperEdit' ? '' : route.name === 'PaperDetail' ? '' : route.path
  }
  return route.path
})
</script>

<style scoped>
.app-sidebar {
  width: 220px !important;
  overflow-y: auto;
}
.el-menu {
  height: 100%;
  border-right: none;
}
</style>
