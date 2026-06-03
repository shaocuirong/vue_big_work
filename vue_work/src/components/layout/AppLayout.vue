<template>
  <div class="app-layout">
    <IconSidebar />
    <main class="main-area">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import IconSidebar from './IconSidebar.vue'
</script>

<style scoped>
.app-layout {
  display: flex;
  height: 100vh;
}

.main-area {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}
</style>
