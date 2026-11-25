/**
 * WebSocket 客户端封装
 * 用于实时监控大屏与后端 WebSocket 端点通信
 */

class RealtimeWebSocket {
  constructor(url, options = {}) {
    this.url = url
    this.reconnectInterval = options.reconnectInterval || 5000
    this.maxReconnectAttempts = options.maxReconnectAttempts || 10
    this.onMessage = options.onMessage || (() => {})
    this.onOpen = options.onOpen || (() => {})
    this.onClose = options.onClose || (() => {})
    this.onError = options.onError || (() => {})

    this.ws = null
    this.reconnectAttempts = 0
    this.isManualClose = false
  }

  connect() {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) return

    try {
      this.ws = new WebSocket(this.url)

      this.ws.onopen = () => {
        console.log('[WebSocket] 连接成功:', this.url)
        this.reconnectAttempts = 0
        this.onOpen()
      }

      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          this.onMessage(data)
        } catch (e) {
          console.warn('[WebSocket] 消息解析失败:', e)
        }
      }

      this.ws.onclose = (event) => {
        console.log('[WebSocket] 连接关闭, code:', event.code)
        this.onClose(event)
        if (!this.isManualClose) {
          this._reconnect()
        }
      }

      this.ws.onerror = (error) => {
        console.warn('[WebSocket] 连接错误:', error)
        this.onError(error)
      }
    } catch (e) {
      console.warn('[WebSocket] 创建连接失败:', e)
      this._reconnect()
    }
  }

  _reconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.warn('[WebSocket] 已达最大重连次数，停止重连')
      return
    }
    this.reconnectAttempts++
    console.log(`[WebSocket] ${this.reconnectInterval / 1000}s 后第 ${this.reconnectAttempts} 次重连...`)
    setTimeout(() => {
      this.connect()
    }, this.reconnectInterval)
  }

  send(data) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(typeof data === 'string' ? data : JSON.stringify(data))
    }
  }

  close() {
    this.isManualClose = true
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }
}

/**
 * 创建实时数据 WebSocket 连接
 * @param {Function} onMessage - 收到消息回调, 参数为解析后的 JSON 数据
 * @returns {RealtimeWebSocket}
 */
export function createRealtimeWS(onMessage) {
  // 自动根据当前页面地址推导 WebSocket URL
  const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
  // 开发环境走 vite 代理对应的后端地址
  const host = location.hostname
  const port = 5000 // Flask 后端端口
  const url = `${protocol}//${host}:${port}/ws/realtime`

  const ws = new RealtimeWebSocket(url, {
    onMessage,
    reconnectInterval: 5000,
    maxReconnectAttempts: 20,
  })

  ws.connect()
  return ws
}

export default RealtimeWebSocket
