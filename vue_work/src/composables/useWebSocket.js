import { ref, onMounted, onUnmounted } from 'vue'
import { useWebSocketStore } from '@/stores/websocket'
import { ElNotification } from 'element-plus'

export function useWebSocket() {
  const ws = ref(null)
  const store = useWebSocketStore()

  function connect() {
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
    const url = `${protocol}//${location.host}/ws`
    ws.value = new WebSocket(url)

    ws.value.onopen = () => store.setConnected(true)
    ws.value.onclose = () => {
      store.setConnected(false)
      setTimeout(connect, 5000)
    }
    ws.value.onerror = () => store.setConnected(false)
    ws.value.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data)
        if (msg.type === 'new_paper') {
          store.addPaper(msg.data)
          ElNotification({
            title: '新论文发布',
            message: msg.data.title,
            type: 'info',
            duration: 4000,
          })
        }
      } catch {}
    }
  }

  function disconnect() {
    if (ws.value) {
      ws.value.onclose = null
      ws.value.close()
      ws.value = null
    }
  }

  onMounted(connect)
  onUnmounted(disconnect)

  return { ws, connected: store.connected }
}
