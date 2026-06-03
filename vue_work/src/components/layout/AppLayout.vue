<template>
  <el-container>
    <AppSidebar />
    <el-container>
      <AppHeader />
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import AppHeader from './AppHeader.vue'
import AppSidebar from './AppSidebar.vue'
</script>

<style scoped>
.el-container {
  height: 100vh;
}
.el-main {
  background: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
}
</style>
