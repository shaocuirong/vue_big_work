<template>
  <AppLayout />
</template>

<script setup>
import { useWebSocket } from '@/composables/useWebSocket'
import AppLayout from '@/components/layout/AppLayout.vue'

// Initialize WebSocket connection (connects on login, disconnects on logout)
useWebSocket()
</script>
