<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <div class="stat-cards">
      <div class="stat-card" v-for="item in statCards" :key="item.label">
        <div class="stat-icon" :style="{ background: item.bg }">
          <el-icon :size="24" :color="item.color"><component :is="item.icon" /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </div>
      </div>
    </div>
    <!-- 图表区域 -->
    <div class="chart-grid">
      <div class="chart-card span-2">
        <div class="card-title">运营静态统计（年度）</div>
        <div class="static-summary">
          <div class="summary-item" v-for="item in staticSummary" :key="item.label">
            <div class="summary-top">
              <span class="summary-label">{{ item.label }}</span>
              <span class="summary-value">{{ item.value }}</span>
            </div>
            <div class="summary-progress">
              <div class="summary-bar" :style="{ width: item.percent + '%', background: item.color }"></div>
            </div>
          </div>
        </div>
      </div>
      <div class="chart-card"><div class="card-title">服务类型分布</div><div ref="chart2" class="chart-box"></div></div>
      <div class="chart-card"><div class="card-title">社区老人数量 TOP10</div><div ref="chart3" class="chart-box"></div></div>
      <div class="chart-card span-2"><div class="card-title">告警级别分布</div><div ref="chart4" class="chart-box"></div></div>
      <div class="chart-card span-2"><div class="card-title">近12月费用趋势</div><div ref="chart5" class="chart-box"></div></div>
      <div class="chart-card"><div class="card-title">工单状态分布</div><div ref="chart6" class="chart-box"></div></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import * as echarts from 'echarts'
import { getOverview, getDashboardServiceType, getDashboardCommunityElder, getDashboardAlertLevel, getDashboardCostMonthly, getDashboardOrderStatus } from '@/api'

const COLORS = ['#2563EB','#10B981','#3B82F6','#6366F1','#14B8A6','#0EA5E9','#8B5CF6','#06B6D4']

const overview = ref({})
const chart2 = ref(null); const chart3 = ref(null)
const chart4 = ref(null); const chart5 = ref(null); const chart6 = ref(null)
let charts = []

const statCards = computed(() => [
  { label: '老人总数', value: (overview.value.elder_count || 0).toLocaleString(), icon: 'User', color: '#2563EB', bg: '#EFF6FF' },
  { label: '工单总数', value: (overview.value.order_count || 0).toLocaleString(), icon: 'Document', color: '#10B981', bg: '#ECFDF5' },
  { label: '今日工单', value: overview.value.today_orders || 0, icon: 'Clock', color: '#0EA5E9', bg: '#F0F9FF' },
  { label: '平均满意度', value: overview.value.avg_score || 0, icon: 'Star', color: '#F59E0B', bg: '#FFFBEB' },
  { label: '待处理告警', value: overview.value.alert_count || 0, icon: 'Bell', color: '#EF4444', bg: '#FEF2F2' },
  { label: '服务人员', value: overview.value.staff_count || 0, icon: 'Avatar', color: '#6366F1', bg: '#EEF2FF' },
])

const staticSummary = computed(() => {
  const order = Number(overview.value.order_count || 0)
  const today = Number(overview.value.today_orders || 0)
  const elder = Number(overview.value.elder_count || 0)
  const alert = Number(overview.value.alert_count || 0)
  const score = Number(overview.value.avg_score || 0)
  return [
    { label: '年累计工单', value: order.toLocaleString(), percent: 100, color: '#2563EB' },
    { label: '今日工单占比', value: `${order ? ((today / order) * 100).toFixed(2) : '0.00'}%`, percent: order ? Math.min(100, (today / order) * 100 * 8) : 0, color: '#10B981' },
    { label: '每百位老人工单', value: elder ? ((order / elder) * 100).toFixed(1) : '0.0', percent: elder ? Math.min(100, (order / elder) * 2) : 0, color: '#0EA5E9' },
    { label: '待处理告警率', value: `${order ? ((alert / order) * 100).toFixed(2) : '0.00'}%`, percent: order ? Math.min(100, (alert / order) * 100 * 6) : 0, color: '#EF4444' },
    { label: '服务满意度', value: `${score.toFixed(1)} / 5.0`, percent: Math.min(100, (score / 5) * 100), color: '#F59E0B' },
  ]
})

const initChart = (el, option) => { const c = echarts.init(el); c.setOption(option); charts.push(c); return c }

onMounted(async () => {
  const [ov, c2, c3, c4, c5, c6] = await Promise.all([
    getOverview(), getDashboardServiceType(),
    getDashboardCommunityElder(), getDashboardAlertLevel(), getDashboardCostMonthly(), getDashboardOrderStatus()
  ])
  overview.value = ov.data

  // 图表2: 服务类型饼图
  initChart(chart2.value, {
    tooltip: { trigger: 'item' },
    series: [{ type: 'pie', radius: ['40%','70%'], data: c2.data, itemStyle: { borderRadius: 6 }, label: { fontSize: 11 }, color: COLORS }]
  })

  // 图表3: 社区老人柱状图
  initChart(chart3.value, {
    tooltip: { trigger: 'axis' }, grid: { left: 80, right: 20, top: 10, bottom: 30 },
    xAxis: { type: 'value' },
    yAxis: { type: 'category', data: c3.data.map(r => r.name).reverse(), axisLabel: { fontSize: 11 } },
    series: [{ type: 'bar', data: c3.data.map(r => r.value).reverse(), itemStyle: { color: new echarts.graphic.LinearGradient(0,0,1,0,[{offset:0,color:'#3B82F6'},{offset:1,color:'#06B6D4'}]), borderRadius: [0,4,4,0] } }]
  })

  // 图表4: 告警级别饼图
  const alertColors = { '一般': '#10B981', '严重': '#F59E0B', '紧急': '#EF4444' }
  initChart(chart4.value, {
    tooltip: { trigger: 'item' },
    legend: { bottom: 0, left: 'center', itemWidth: 10, itemHeight: 10, textStyle: { fontSize: 11, color: '#4B5563' } },
    series: [{
      type: 'pie',
      radius: ['42%','68%'],
      center: ['50%', '46%'],
      avoidLabelOverlap: true,
      data: c4.data.map(r => ({ ...r, itemStyle: { color: alertColors[r.name] || '#6B7280' } })),
      label: { show: false },
      labelLine: { show: false }
    }]
  })

  // 图表5: 费用趋势
  initChart(chart5.value, {
    tooltip: { trigger: 'axis' }, legend: { data: ['总费用','政府补贴','自付金额'], top: 0, textStyle: { fontSize: 11 } },
    grid: { left: 60, right: 20, top: 30, bottom: 30 },
    xAxis: { type: 'category', data: c5.data.map(r => r.month), axisLabel: { fontSize: 11 } },
    yAxis: { type: 'value' },
    series: [
      { name: '总费用', type: 'bar', data: c5.data.map(r => r.total), itemStyle: { color: '#2563EB' } },
      { name: '政府补贴', type: 'bar', data: c5.data.map(r => r.subsidy), itemStyle: { color: '#10B981' } },
      { name: '自付金额', type: 'line', data: c5.data.map(r => r.self_pay), itemStyle: { color: '#EF4444' } },
    ]
  })

  // 图表6: 工单状态饼图
  initChart(chart6.value, {
    tooltip: { trigger: 'item' },
    series: [{ type: 'pie', radius: ['40%','70%'], data: c6.data, itemStyle: { borderRadius: 6 }, label: { fontSize: 11 }, color: COLORS }]
  })

  window.addEventListener('resize', handleResize)
})

const handleResize = () => charts.forEach(c => c.resize())
onUnmounted(() => { window.removeEventListener('resize', handleResize); charts.forEach(c => c.dispose()) })
</script>

<style scoped lang="scss">
.dashboard { padding: 20px; }
.stat-cards {
  display: grid; grid-template-columns: repeat(6, 1fr); gap: 16px; margin-bottom: 20px;
}
.stat-card {
  background: #fff; border-radius: 10px; padding: 18px; display: flex; align-items: center; gap: 14px;
  box-shadow: 0 1px 3px rgba(0,0,0,.06);
}
.stat-icon { width: 48px; height: 48px; border-radius: 12px; display: flex; align-items: center; justify-content: center; }
.stat-value { font-size: 22px; font-weight: 700; color: #111827; }
.stat-label { font-size: 13px; color: #6B7280; margin-top: 2px; }
.chart-grid {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;
}
.chart-card {
  background: #fff; border-radius: 10px; padding: 16px; box-shadow: 0 1px 3px rgba(0,0,0,.06);
  &.span-2 { grid-column: span 2; }
}
.card-title { font-size: 14px; font-weight: 600; color: #374151; margin-bottom: 8px; }
.chart-box { height: 280px; }
.static-summary {
  height: 280px; padding: 4px 2px;
  display: flex; flex-direction: column; justify-content: space-between;
}
.summary-item { margin-bottom: 8px; }
.summary-top {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 6px;
}
.summary-label { font-size: 13px; color: #4B5563; }
.summary-value { font-size: 14px; font-weight: 700; color: #111827; }
.summary-progress {
  width: 100%; height: 8px; border-radius: 999px; background: #EEF2F7; overflow: hidden;
}
.summary-bar {
  height: 100%; border-radius: 999px; transition: width .3s ease;
}
</style>
