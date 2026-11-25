<template>
  <div class="screen-wrapper">
  <div class="screen-page">
    <div class="screen-header">
      <a class="screen-back" href="/" target="_self">< 返回管理台</a>
      <span class="screen-title">社区养老服务数据分析系统 — 综合概览</span>
      <span class="screen-time">{{ currentTime }}</span>
    </div>
    <div class="screen-body">
      <!-- Row 1 -->
      <div class="screen-row" style="flex:1.1">
        <div class="screen-panel panel-core" style="flex:0.8">
          <div class="panel-title">核心指标</div>
          <div class="panel-content core-stats">
            <div class="stat-num-card" v-for="s in stats" :key="s.label">
              <div class="num">{{ s.value }}</div>
              <div class="label">{{ s.label }}</div>
            </div>
          </div>
        </div>
        <div class="screen-panel" style="flex:1.5"><div class="panel-title">各社区老人数量分布 (L1)</div><div class="panel-content" ref="c1"></div></div>
        <div class="screen-panel" style="flex:1"><div class="panel-title">老人年龄段与健康分布 (L2)</div><div class="panel-content" ref="c2"></div></div>
      </div>
      <!-- Row 2 -->
      <div class="screen-row" style="flex:1">
        <div class="screen-panel panel-order-stats" style="flex:0.8"><div class="panel-title">服务工单统计 (L3)</div><div class="panel-content" ref="c3"></div></div>
        <div class="screen-panel" style="flex:1.5"><div class="panel-title">月度工单趋势 (L4)</div><div class="panel-content" ref="c4"></div></div>
        <div class="screen-panel" style="flex:1"><div class="panel-title">满意度多维分析 (L5)</div><div class="panel-content" ref="c5"></div></div>
      </div>
      <!-- Row 3 -->
      <div class="screen-row" style="flex:1">
        <div class="screen-panel" style="flex:0.8"><div class="panel-title">费用结算分析 (L8)</div><div class="panel-content" ref="c8"></div></div>
        <div class="screen-panel" style="flex:1">  <div class="panel-title">居住状态与服务关联 (L7)</div><div class="panel-content" ref="c7"></div></div>
        <div class="screen-panel panel-l6" style="flex:0.7"><div class="panel-title">活动参与度 (L6)</div><div class="panel-content" ref="c6"></div></div>
        <div class="screen-panel" style="flex:0.8"><div class="panel-title">人员绩效 TOP10 (L9)</div><div class="panel-content rank-list" style="overflow-y:auto">
          <div class="rank-item" v-for="(r,i) in rankData" :key="i">
            <span class="rank-num" :class="{'top1':i===0,'top2':i===1,'top3':i===2}">{{ i+1 }}</span>
            <span class="rank-name">{{ r.name }}</span>
            <span class="rank-value">{{ r.avg_score || '-' }}分 / {{ r.order_count }}单</span>
          </div>
        </div></div>
      </div>
    </div>
  </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { screenApi } from '@/api'
import { SCREEN_COLORS as COLORS, initScreenChart } from '@/utils/echarts-theme'
import '@/styles/screen.scss'

const currentTime = ref('')
const stats = ref([])
const rankData = ref([])
const c1=ref(null); const c2=ref(null); const c3=ref(null); const c4=ref(null)
const c5=ref(null); const c6=ref(null); const c7=ref(null); const c8=ref(null)
let charts = []; let timer = null

const init = (el, opt) => { const c = initScreenChart(el, opt, echarts); charts.push(c) }
const isCompactScreen = () => window.innerWidth <= 1600 || window.innerHeight <= 900
const shortName = (name, max = 4) => (name && name.length > max ? `${name.slice(0, max)}…` : name || '')

const onResize = () => { charts.forEach(c => c && c.resize()) }

onMounted(async () => {
  window.addEventListener('resize', onResize)
  timer = setInterval(() => { currentTime.value = new Date().toLocaleString('zh-CN') }, 1000)
  currentTime.value = new Date().toLocaleString('zh-CN')

  const [ov,l1,l2,l3,l4,l5,l6,l7,l8,l9] = await Promise.all([
    screenApi.overviewStats(), screenApi.L1(), screenApi.L2(), screenApi.L3(), screenApi.L4(),
    screenApi.L5(), screenApi.L6(), screenApi.L7(), screenApi.L8(), screenApi.L9()
  ])

  stats.value = [
    { label: '老人总数', value: ov.data.elder_count?.toLocaleString() },
    { label: '工单总数', value: ov.data.order_count?.toLocaleString() },
    { label: '今日工单', value: ov.data.today_orders },
    { label: '平均满意度', value: ov.data.avg_satisfaction },
    { label: '总费用(万)', value: (ov.data.total_cost/10000).toFixed(1) },
  ]
  rankData.value = l9.data || []
  await nextTick()

  // L1 柱状图
  init(c1.value, {
    tooltip: { trigger: 'axis' }, grid: { left: 80, right: 20, top: 10, bottom: 25, containLabel: true },
    xAxis: { type: 'category', data: l1.data.map(r=>r.name), axisLabel:{fontSize:10,color:'#94A3B8',rotate:30} },
    yAxis: { type: 'value', splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}} },
    series: [{ type:'bar', data: l1.data.map(r=>r.value), itemStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'#3B82F6'},{offset:1,color:'#06B6D4'}]),borderRadius:[3,3,0,0]} }]
  })

  // L2 堆叠柱状图
  const ageGroups = [...new Set(l2.data.map(r=>r.age_group))]
  const healthLevels = [...new Set(l2.data.map(r=>r.health_level))]
  init(c2.value, {
    tooltip: { trigger: 'axis' }, legend: { data: healthLevels, top: 0, textStyle:{fontSize:10,color:'#94A3B8'} },
    grid: { left: 40, right: 10, top: 30, bottom: 25, containLabel: true },
    xAxis: { type: 'category', data: ageGroups, axisLabel:{fontSize:10,color:'#94A3B8'} },
    yAxis: { type: 'value', splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}} },
    series: healthLevels.map((hl,i) => ({
      name: hl, type: 'bar', stack: 'total',
      data: ageGroups.map(ag => { const r = l2.data.find(x=>x.age_group===ag&&x.health_level===hl); return r ? r.count : 0 }),
      itemStyle: { color: COLORS[i % COLORS.length] }
    }))
  })

  // L3 环形图
  const compact = isCompactScreen()
  init(c3.value, {
    tooltip: { trigger:'item' },
    legend: {
      type: 'scroll',
      bottom: 0,
      textStyle: { color: '#94A3B8', fontSize: compact ? 9 : 10 }
    },
    series: [{
      type:'pie',
      radius: compact ? ['30%','56%'] : ['35%','65%'],
      center: ['50%', compact ? '42%' : '50%'],
      avoidLabelOverlap: true,
      data: l3.data,
      itemStyle:{borderRadius:4},
      label: compact
        ? { show: true, position: 'inside', formatter: '{d}%', color: '#E2E8F0', fontSize: 9 }
        : { show: true, formatter: '{b}: {d}%', color:'#94A3B8', fontSize:10 },
      labelLine: { show: !compact },
      color: COLORS
    }]
  })

  // L4 折线图 - 按月汇总
  const months = [...new Set(l4.data.map(r=>r.month))].sort()
  const types = [...new Set(l4.data.map(r=>r.service_type))]
  init(c4.value, {
    tooltip: { trigger: 'axis' }, legend: { data: types.slice(0,4), top:0, textStyle:{fontSize:10,color:'#94A3B8'} },
    grid: { left: 45, right: 10, top: 30, bottom: 25, containLabel: true },
    xAxis: { type: 'category', data: months, axisLabel:{fontSize:9,color:'#94A3B8'} },
    yAxis: { type: 'value', splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}} },
    series: types.slice(0,4).map((t,i) => ({
      name: t, type: 'line', smooth: true,
      data: months.map(m => { const r = l4.data.find(x=>x.month===m&&x.service_type===t); return r ? r.count : 0 }),
      itemStyle: { color: COLORS[i] }
    }))
  })

  // L5 雷达图
  const l5Data = compact ? l5.data.slice(0, 6) : l5.data
  init(c5.value, {
    tooltip: {
      trigger: 'item',
      confine: true,
      formatter: (p) => {
        if (!p || !Array.isArray(p.value)) return ''
        const lines = p.value.map((v, i) => `${l5Data[i]?.service_type || `维度${i + 1}`}: ${Number(v).toFixed(2)}`)
        return `${p.name || '评分'}<br/>${lines.join('<br/>')}`
      }
    },
    radar: {
      indicator: l5Data.map(r=>({ name: shortName(r.service_type, compact ? 3 : 4), max: 5 })),
      center: ['50%', compact ? '55%' : '52%'],
      radius: compact ? '52%' : '65%',
      name: { textStyle: { color: '#94A3B8', fontSize: compact ? 9 : 10 } },
      splitArea:{areaStyle:{color:['rgba(59,130,246,.05)','rgba(59,130,246,.1)']}},
      axisLine:{lineStyle:{color:'rgba(59,130,246,.2)'}},
      splitLine:{lineStyle:{color:'rgba(59,130,246,.15)'}}
    },
    series: [{ type: 'radar', data: [
      { name:'综合', value: l5Data.map(r=>r.avg_score), lineStyle:{color:'#3B82F6'}, areaStyle:{color:'rgba(59,130,246,.2)'} },
      { name:'态度', value: l5Data.map(r=>r.avg_attitude), lineStyle:{color:'#10B981'}, areaStyle:{color:'rgba(16,185,129,.1)'} },
    ]}]
  })

  // L6 活动参与度
  init(c6.value, {
    tooltip: { trigger: 'axis' }, grid: { left: 55, right: 10, top: compact ? 58 : 10, bottom: compact ? 10 : 50, containLabel: true },
    xAxis: {
      type: 'category',
      data: l6.data.map(r=>r.activity_type),
      axisLabel:{
        fontSize: compact ? 8 : 9,
        color:'#94A3B8',
        rotate: compact ? 36 : 40,
        margin: compact ? 10 : 8,
        hideOverlap: true
      }
    },
    yAxis: {
      type: 'value',
      splitNumber: compact ? 4 : 5,
      axisLabel: { fontSize: compact ? 8 : 9, color: '#94A3B8', margin: compact ? 10 : 8 },
      splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}}
    },
    series: [{ type:'bar', data: l6.data.map(r=>r.participants), itemStyle:{color:'#10B981',borderRadius:[3,3,0,0]} }]
  })

  // L7 热力图
  const livings = [...new Set(l7.data.map(r=>r.living_status))]
  const sTypes = [...new Set(l7.data.map(r=>r.service_type))]
  const heatData = l7.data.map(r => [sTypes.indexOf(r.service_type), livings.indexOf(r.living_status), r.count])
  init(c7.value, {
    tooltip: { formatter: p => `${sTypes[p.data[0]]} × ${livings[p.data[1]]}: ${p.data[2]}` },
    grid: { left: 80, right: 30, top: 10, bottom: 50, containLabel: true },
    xAxis: { type: 'category', data: sTypes, axisLabel:{fontSize:9,color:'#94A3B8',rotate:35} },
    yAxis: { type: 'category', data: livings, axisLabel:{fontSize:10,color:'#94A3B8'} },
    visualMap: { min: 0, max: Math.max(...heatData.map(d=>d[2]),1), calculable: true, orient:'horizontal', left:'center', bottom:0, textStyle:{color:'#94A3B8',fontSize:10}, inRange:{color:['#0B1437','#1E3A5F','#2563EB','#60A5FA']} },
    series: [{ type: 'heatmap', data: heatData, label:{show:false} }]
  })

  // L8 费用柱状图
  const cd = l8.data.community_cost || []
  const costData = compact ? cd.slice(0, 7) : cd.slice(0, 10)
  const maxCost = Math.max(...costData.map(r => (r.subsidy || 0) + (r.insurance || 0) + (r.self_pay || 0)), 0)
  init(c8.value, {
    tooltip: { trigger:'axis' },
    legend: compact
      ? {
          top: 0,
          right: 6,
          itemWidth: 10,
          itemHeight: 6,
          itemGap: 10,
          textStyle: { color: '#94A3B8', fontSize: 9 }
        }
      : {
          top: 0,
          right: 10,
          textStyle: { color: '#94A3B8', fontSize: 10 }
        },
    grid: compact
      ? { left: 72, right: 12, top: 30, bottom: 18, containLabel: true }
      : { left: 60, right: 10, top: 10, bottom: 50, containLabel: true },
    xAxis: compact
      ? {
          type:'value',
          max: maxCost ? Math.ceil(maxCost / 10000) * 10000 : undefined,
          splitNumber: 4,
          axisLabel: {
            color: '#94A3B8',
            fontSize: 8,
            hideOverlap: true,
            formatter: v => `${Math.round(v / 10000)}万`
          },
          splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}}
        }
      : {
          type:'category',
          data: costData.map(r=>r.community_name),
          axisLabel:{
            fontSize: 9,
            color:'#94A3B8',
            rotate: 35,
            margin: 8,
            formatter: v => shortName(v, 5)
          }
        },
    yAxis: compact
      ? {
          type:'category',
          data: costData.map(r=>shortName(r.community_name, 4)),
          axisLabel:{ fontSize: 9, color:'#94A3B8' }
        }
      : { type:'value', splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}} },
    series: [
      {
        name:'补贴',
        type:'bar',
        stack:'cost',
        data:costData.map(r=>r.subsidy),
        itemStyle:{color:'#10B981'},
        barMaxWidth: compact ? 14 : 24
      },
      {
        name:'医保',
        type:'bar',
        stack:'cost',
        data:costData.map(r=>r.insurance),
        itemStyle:{color:'#06B6D4'},
        barMaxWidth: compact ? 14 : 24
      },
      {
        name:'自付',
        type:'bar',
        stack:'cost',
        data:costData.map(r=>r.self_pay),
        itemStyle:{color:'#3B82F6'},
        barMaxWidth: compact ? 14 : 24
      },
    ]
  })
  requestAnimationFrame(onResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', onResize)
  clearInterval(timer)
  charts.forEach(c=>c.dispose())
})
</script>

<style scoped>
.panel-core .core-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  align-content: center;
}

.panel-core .core-stats .stat-num-card {
  min-width: 0;
}

@media (max-width: 1600px), (max-height: 900px) {
  .panel-core .core-stats {
    gap: 6px;
  }

  .panel-core .core-stats .stat-num-card {
    padding: 8px 6px;
  }

  .panel-core .core-stats .stat-num-card .num {
    font-size: 24px;
    line-height: 1.15;
  }

  .panel-core .core-stats .stat-num-card .label {
    font-size: 11px;
  }

  /* L6 专门下沉 */
  .screen-panel.panel-l6 {
    padding-top: 24px !important;
  }
}
</style>
