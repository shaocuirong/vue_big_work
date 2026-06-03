import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useWebSocketStore } from '@/stores/websocket'
import { useAuthStore } from '@/stores/auth'
import { ElNotification } from 'element-plus'

export function useWebSocket() {
  const ws = ref(null)
  const wsStore = useWebSocketStore()
  const authStore = useAuthStore()
  let retryCount = 0
  const maxRetryMs = 30000
  let retryTimer = null
  let intentionallyClosed = false

  function getBackoffDelay() {
    // Exponential backoff: 1s, 2s, 4s, 8s, 16s, capped at 30s
    const delay = Math.min(1000 * Math.pow(2, retryCount), maxRetryMs)
    return delay
  }

  function connect() {
    if (!authStore.isAuthenticated) return
    if (ws.value && (ws.value.readyState === WebSocket.OPEN || ws.value.readyState === WebSocket.CONNECTING)) return

    intentionallyClosed = false
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
    const url = `${protocol}//${location.host}/ws`

    try {
      ws.value = new WebSocket(url)
    } catch {
      scheduleReconnect()
      return
    }

    ws.value.onopen = () => {
      wsStore.setConnected(true)
      retryCount = 0
    }

    ws.value.onclose = () => {
      wsStore.setConnected(false)
      ws.value = null
      if (!intentionallyClosed) {
        scheduleReconnect()
      }
    }

    ws.value.onerror = () => {
      wsStore.setConnected(false)
      // onclose will be called after onerror, triggering reconnect
    }

    ws.value.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data)
        if (msg.type === 'new_paper') {
          wsStore.addPaper(msg.data)
          ElNotification({
            title: '新论文发布',
            message: msg.data.title || '有新论文提交',
            type: 'info',
            duration: 4000,
          })
        }
      } catch {
        // ignore parse errors
      }
    }
  }

  function scheduleReconnect() {
    if (retryTimer) clearTimeout(retryTimer)
    if (!authStore.isAuthenticated) return
    const delay = getBackoffDelay()
    retryCount++
    retryTimer = setTimeout(() => {
      connect()
    }, delay)
  }

  function disconnect() {
    intentionallyClosed = true
    if (retryTimer) {
      clearTimeout(retryTimer)
      retryTimer = null
    }
    if (ws.value) {
      ws.value.onclose = null
      ws.value.onerror = null
      ws.value.close()
      ws.value = null
    }
    wsStore.setConnected(false)
    retryCount = 0
  }

  // Watch auth state: connect on login, disconnect on logout
  watch(
    () => authStore.isAuthenticated,
    (isAuth) => {
      if (isAuth) {
        connect()
      } else {
        disconnect()
      }
    },
    { immediate: true }
  )

  onUnmounted(() => {
    disconnect()
  })

  return { ws, connected: wsStore.connected }
}
