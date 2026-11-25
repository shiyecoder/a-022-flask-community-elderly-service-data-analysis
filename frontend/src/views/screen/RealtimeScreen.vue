<template>
  <div class="screen-wrapper">
  <div class="screen-page">
    <div class="screen-header">
      <a class="screen-back" href="/" target="_self">&lt; 返回管理台</a>
      <span class="screen-title">社区养老服务数据分析系统 — 实时监控 (Spark Streaming)</span>
      <span class="screen-time">{{ currentTime }}</span>
      <span class="ws-status" :class="wsConnected ? 'connected' : 'disconnected'">
        {{ wsConnected ? 'WebSocket 已连接' : '轮询模式' }}
      </span>
    </div>
    <div class="screen-body">
      <!-- Row 1 -->
      <div class="screen-row" style="flex:1">
        <div class="screen-panel" style="flex:0.7">
          <div class="panel-title">实时工单状态 (R1)</div>
          <div class="panel-content" style="display:flex;flex-wrap:wrap;gap:8px;align-content:center">
            <div class="stat-num-card" style="flex:1;min-width:45%" v-for="s in orderStats" :key="s.name">
              <div class="num" :style="{color: s.color}">{{ s.value }}</div>
              <div class="label">{{ s.name }}</div>
            </div>
          </div>
        </div>
        <div class="screen-panel" style="flex:1.5"><div class="panel-title">各社区实时服务热度 (R3)</div><div class="panel-content" ref="c3"></div></div>
        <div class="screen-panel" style="flex:0.8"><div class="panel-title">告警级别分布 (R4)</div><div class="panel-content" ref="c4"></div></div>
      </div>
      <!-- Row 2 -->
      <div class="screen-row" style="flex:1">
        <div class="screen-panel" style="flex:0.9">
          <div class="panel-title">实时健康告警 (R2)</div>
          <div class="panel-content scroll-list">
            <div class="scroll-item" v-for="(a, idx) in alertList" :key="idx">
              <span :style="{color: levelColor(a.alert_level)}">【{{ a.alert_level }}】</span>
              <span>{{ a.elder_name }} - {{ a.alert_type }}</span>
              <span style="color:#64748B;font-size:11px">{{ (a.alert_time || '').slice(5,16) }}</span>
            </div>
            <div v-if="!alertList.length" style="text-align:center;color:#475569;padding:20px">暂无告警</div>
          </div>
        </div>
        <div class="screen-panel" style="flex:1.2"><div class="panel-title">实时服务类型分布 (R6)</div><div class="panel-content" ref="c6"></div></div>
        <div class="screen-panel" style="flex:0.9">
          <div class="panel-title">服务人员工作量 TOP10 (R5)</div>
          <div class="panel-content rank-list" style="overflow-y:auto">
            <div class="rank-item" v-for="(r,i) in staffRank" :key="i">
              <span class="rank-num" :class="{'top1':i===0,'top2':i===1,'top3':i===2}">{{ i+1 }}</span>
              <span class="rank-name">{{ r.name }}</span>
              <span class="rank-value">{{ r.order_count }}单 / {{ r.completed }}完</span>
            </div>
            <div v-if="!staffRank.length" style="text-align:center;color:#475569;padding:20px">暂无数据</div>
          </div>
        </div>
      </div>
    </div>
  </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { screenApi } from '@/api'
import { createRealtimeWS } from '@/utils/websocket'
import { SCREEN_COLORS, ALERT_COLORS, STATUS_COLORS, darkBaseOption, initScreenChart } from '@/utils/echarts-theme'
import '@/styles/screen.scss'

const currentTime = ref('')
const orderStats = ref([])
const alertList = ref([])
const staffRank = ref([])
const wsConnected = ref(false)
const c3 = ref(null); const c4 = ref(null); const c6 = ref(null)
let charts = []; let timer = null; let refreshTimer = null; let wsClient = null

const init = (el, opt) => { const c = initScreenChart(el, opt, echarts); charts.push(c); return c }
const levelColor = l => ALERT_COLORS[l] || '#94A3B8'
const isCompactScreen = () => window.innerWidth <= 1600 || window.innerHeight <= 900

const onResize = () => { charts.forEach(c => c && c.resize()) }

/** 将 API 或 WebSocket 的数据更新到图表和变量 */
const updateUI = (data) => {
  const r1 = data.R1 || data.r1 || []
  const r2 = data.R2 || data.r2 || []
  const r3 = data.R3 || data.r3 || []
  const r4 = data.R4 || data.r4 || []
  const r5 = data.R5 || data.r5 || []
  const r6 = data.R6 || data.r6 || []

  orderStats.value = (Array.isArray(r1) ? r1 : []).map(r => ({
    name: r.name, value: r.value, color: STATUS_COLORS[r.name] || '#60A5FA'
  }))
  alertList.value = (Array.isArray(r2) ? r2 : []).slice(0, 15)
  staffRank.value = Array.isArray(r5) ? r5 : []

  if (charts[0]) {
    charts[0].setOption({
      xAxis: { data: (Array.isArray(r3) ? r3 : []).map(r => r.name) },
      series: [{ data: (Array.isArray(r3) ? r3 : []).map(r => r.value) }]
    })
  }
  if (charts[1]) { charts[1].setOption({ series: [{ data: Array.isArray(r4) ? r4 : [] }] }) }
  if (charts[2]) { charts[2].setOption({ series: [{ data: Array.isArray(r6) ? r6 : [] }] }) }
}

/** HTTP 轮询加载数据 (作为 WebSocket 的降级方案) */
const loadDataViaHTTP = async () => {
  const [r1, r2, r3, r4, r5, r6] = await Promise.all([
    screenApi.R1(), screenApi.R2(), screenApi.R3(), screenApi.R4(), screenApi.R5(), screenApi.R6()
  ])
  updateUI({
    R1: r1.data, R2: r2.data, R3: r3.data,
    R4: r4.data, R5: r5.data, R6: r6.data
  })
}

onMounted(async () => {
  window.addEventListener('resize', onResize)
  timer = setInterval(() => { currentTime.value = new Date().toLocaleString('zh-CN') }, 1000)
  currentTime.value = new Date().toLocaleString('zh-CN')

  await nextTick()
  const compact = isCompactScreen()

  // 初始化图表
  init(c3.value, {
    tooltip: { trigger: 'axis' }, grid: { left: 80, right: 20, top: 10, bottom: 30, containLabel: true },
    xAxis: { type: 'category', data: [], axisLabel: { fontSize: 9, color: '#94A3B8', rotate: 30 } },
    yAxis: { type: 'value', splitLine: { lineStyle: { color: 'rgba(59,130,246,.1)' } } },
    series: [{ type: 'bar', data: [], itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#3B82F6' }, { offset: 1, color: '#06B6D4' }]), borderRadius: [3, 3, 0, 0] } }]
  })
  init(c4.value, {
    tooltip: { trigger: 'item' },
    series: [{ type: 'pie', radius: ['35%', '65%'], data: [], label: { color: '#94A3B8', fontSize: 11 },
      itemStyle: { borderRadius: 4 }, color: Object.values(ALERT_COLORS) }]
  })
  init(c6.value, {
    tooltip: { trigger: 'item' },
    legend: {
      type: 'scroll',
      top: 0,
      textStyle: { color: '#94A3B8', fontSize: compact ? 9 : 10 }
    },
    series: [{
      type: 'pie',
      radius: compact ? ['30%', '55%'] : ['35%', '65%'],
      center: ['50%', compact ? '58%' : '54%'],
      data: [],
      label: compact
        ? { show: true, position: 'inside', formatter: '{d}%', color: '#E2E8F0', fontSize: 9 }
        : { color: '#94A3B8', fontSize: 11 },
      labelLine: { show: !compact },
      itemStyle: { borderRadius: 4 },
      color: SCREEN_COLORS
    }]
  })

  // 先通过 HTTP 加载一次初始数据
  await loadDataViaHTTP()
  requestAnimationFrame(onResize)

  // 尝试建立 WebSocket 连接
  try {
    wsClient = createRealtimeWS((data) => {
      if (!data.error) {
        wsConnected.value = true
        updateUI(data)
      }
    })
    // 设置一个超时：如果 3 秒内 WebSocket 没连上，启用轮询
    setTimeout(() => {
      if (!wsConnected.value) {
        console.log('[RealtimeScreen] WebSocket 未连接, 降级为轮询模式')
        refreshTimer = setInterval(loadDataViaHTTP, 10000)
      }
    }, 3000)
  } catch (e) {
    // WebSocket 不可用，使用轮询
    console.log('[RealtimeScreen] WebSocket 不可用, 使用轮询模式')
    refreshTimer = setInterval(loadDataViaHTTP, 10000)
  }
})

onUnmounted(() => {
  window.removeEventListener('resize', onResize)
  clearInterval(timer)
  clearInterval(refreshTimer)
  if (wsClient) wsClient.close()
  charts.forEach(c => c.dispose())
})
</script>

<style scoped>
.ws-status {
  position: absolute;
  right: 160px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 11px;
  padding: 2px 10px;
  border-radius: 10px;
}
.ws-status.connected {
  color: #10B981;
  background: rgba(16, 185, 129, .15);
}
.ws-status.disconnected {
  color: #F59E0B;
  background: rgba(245, 158, 11, .15);
}
</style>
