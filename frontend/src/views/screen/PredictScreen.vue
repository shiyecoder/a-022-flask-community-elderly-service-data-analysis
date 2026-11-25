<template>
  <div class="screen-wrapper predict-screen">
  <div class="screen-page">
    <div class="screen-header">
      <a class="screen-back" href="/" target="_self">&lt; 返回管理台</a>
      <span class="screen-title">社区养老服务数据分析系统 — 预测分析 (Spark MLlib)</span>
      <span class="screen-time">{{ currentTime }}</span>
    </div>
    <div class="screen-body">
      <div class="screen-row" style="flex:1">
        <div class="screen-panel" style="flex:1.2">
          <div class="panel-title">未来服务需求量预测 (P1 - 线性回归)</div>
          <div class="panel-content" ref="c1"></div>
        </div>
        <div class="screen-panel" style="flex:0.8">
          <div class="panel-title">老人健康风险预测 (P2 - 决策树)</div>
          <div class="panel-content" ref="c2"></div>
        </div>
      </div>
      <div class="screen-row" style="flex:1">
        <div class="screen-panel" style="flex:1.2">
          <div class="panel-title">服务满意度趋势预测 (P3 - 线性回归)</div>
          <div class="panel-content" ref="c3"></div>
        </div>
        <div class="screen-panel" style="flex:0.8">
          <div class="panel-title">服务高峰时段预测 (P4 - 随机森林)</div>
          <div class="panel-content" ref="c4"></div>
        </div>
      </div>
      <!-- 模型评估指标 -->
      <div class="screen-row" style="flex:0.25" v-if="metrics.length">
        <div class="screen-panel" style="flex:1">
          <div class="panel-title">模型评估指标</div>
          <div class="panel-content metrics-content" style="display:flex;gap:12px;align-items:center;justify-content:center;flex-wrap:wrap">
            <div v-for="m in metrics" :key="m.model_name+m.metric_name"
                 class="stat-num-card metrics-card" style="flex:0 0 auto;min-width:120px;padding:6px 12px">
              <div class="num" style="font-size:16px">{{ formatMetric(m.metric_value) }}</div>
              <div class="label" style="font-size:10px">{{ m.model_name }} {{ m.metric_name }}</div>
            </div>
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
import { RISK_COLORS, initScreenChart } from '@/utils/echarts-theme'
import '@/styles/screen.scss'

const currentTime = ref('')
const c1=ref(null); const c2=ref(null); const c3=ref(null); const c4=ref(null)
const metrics = ref([])
let charts = []; let timer = null
const init = (el, opt) => { const c = initScreenChart(el, opt, echarts); charts.push(c) }
const formatMetric = v => v != null ? (v < 1 && v > -1 ? v.toFixed(4) : v.toFixed(2)) : '-'
const isCompactScreen = () => window.innerWidth <= 1600 || window.innerHeight <= 900

const onResize = () => {
  charts.forEach(c => c && c.resize())
}

onMounted(async () => {
  window.addEventListener('resize', onResize)
  timer = setInterval(() => { currentTime.value = new Date().toLocaleString('zh-CN') }, 1000)
  currentTime.value = new Date().toLocaleString('zh-CN')

  const [p1,p2,p3,p4,mm] = await Promise.all([
    screenApi.P1(), screenApi.P2(), screenApi.P3(), screenApi.P4(), screenApi.modelMetrics()
  ])

  metrics.value = mm.data || []
  await nextTick()
  const compact = isCompactScreen()

  // ========== P1 需求量预测 ==========
  const p1Data = p1.data || []
  const allMonths = p1Data.map(r => r.month)
  const actualCounts = p1Data.map(r => r.actual_count)
  const predictedCounts = p1Data.map(r => r.predicted_count)
  // 区分历史/预测：如果有 is_forecast 字段
  const hasForecast = p1Data.some(r => r.is_forecast === 1)

  if (hasForecast) {
    // Spark 结果：包含历史实际值+模型预测值+未来预测值
    const historyActual = p1Data.map(r => r.is_forecast === 0 ? r.actual_count : null)
    const historyPredicted = p1Data.map(r => r.predicted_count)
    // 预测线从历史最后一个点开始连接
    const lastHistIdx = p1Data.reduce((acc, r, i) => r.is_forecast === 0 ? i : acc, 0)
    const forecastLine = p1Data.map((r, i) => i >= lastHistIdx ? r.predicted_count : null)

    init(c1.value, {
      tooltip:{trigger:'axis'}, legend:{data:['实际值','模型拟合','未来预测'],top:5},
      grid:{left:50,right:20,top:40,bottom:30,containLabel:true},
      xAxis:{type:'category',data:allMonths,axisLabel:{fontSize:9,color:'#94A3B8'}},
      yAxis:{type:'value',splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}}},
      series:[
        { name:'实际值',type:'line',smooth:true,data:historyActual,
          itemStyle:{color:'#3B82F6'},areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'rgba(59,130,246,.3)'},{offset:1,color:'rgba(59,130,246,.02)'}])} },
        { name:'模型拟合',type:'line',smooth:true,data:historyPredicted,
          lineStyle:{type:'dotted',color:'#10B981',width:1},itemStyle:{color:'#10B981'},symbol:'none' },
        { name:'未来预测',type:'line',smooth:true,data:forecastLine,
          lineStyle:{type:'dashed',color:'#F59E0B',width:2},itemStyle:{color:'#F59E0B'},
          areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'rgba(245,158,11,.2)'},{offset:1,color:'rgba(245,158,11,.02)'}])} }
      ]
    })
  } else {
    // 回退模式：仅历史数据，前端线性外推
    const months = p1Data.map(r => r.month)
    const counts = p1Data.map(r => r.actual_count || r.count || 0)
    const lastN = counts.slice(-6)
    const avgInc = lastN.length > 1 ? (lastN[lastN.length-1] - lastN[0]) / lastN.length : 0
    const predMonths = []; const predCounts = []
    if (months.length) {
      const lm = months[months.length-1]
      for (let i = 1; i <= 3; i++) {
        const [y, m] = lm.split('-').map(Number)
        const nm = m + i > 12 ? m+i-12 : m+i
        const ny = m + i > 12 ? y+1 : y
        predMonths.push(`${ny}-${String(nm).padStart(2,'0')}`)
        predCounts.push(Math.max(0, Math.round(counts[counts.length-1] + avgInc * i)))
      }
    }
    init(c1.value, {
      tooltip:{trigger:'axis'}, legend:{data:['实际值','预测值'],top:5},
      grid:{left:50,right:20,top:35,bottom:30,containLabel:true},
      xAxis:{type:'category',data:[...months,...predMonths],axisLabel:{fontSize:9,color:'#94A3B8'}},
      yAxis:{type:'value',splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}}},
      series:[
        { name:'实际值',type:'line',smooth:true,data:[...counts,...Array(3).fill(null)],
          itemStyle:{color:'#3B82F6'},areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'rgba(59,130,246,.3)'},{offset:1,color:'rgba(59,130,246,.02)'}])} },
        { name:'预测值',type:'line',smooth:true,data:[...Array(counts.length-1).fill(null),counts[counts.length-1],...predCounts],
          lineStyle:{type:'dashed',color:'#F59E0B'},itemStyle:{color:'#F59E0B'} }
      ]
    })
  }

  // ========== P2 健康风险预测 ==========
  const p2Data = p2.data || {}
  const riskSummary = p2Data.summary || p2Data || []
  const riskColors = RISK_COLORS
  const pieData = (Array.isArray(riskSummary) ? riskSummary : []).map(r => ({
    name: r.risk_level, value: r.count,
    itemStyle: { color: riskColors[r.risk_level] || '#6B7280' }
  }))

  init(c2.value, {
    tooltip:{trigger:'item'},
    legend: { type: 'scroll', top: 0, textStyle: { color: '#94A3B8', fontSize: compact ? 9 : 10 } },
    series:[{type:'pie',radius: compact ? ['28%','50%'] : ['30%','55%'],data:pieData,
      label: compact
        ? { show: true, position: 'inside', formatter: '{d}%', color: '#E2E8F0', fontSize: 9 }
        : { color:'#94A3B8',fontSize:12,formatter:'{b}\n{c}人 ({d}%)' },
      labelLine: { show: !compact },
      center: ['50%', compact ? '55%' : '50%']}]
  })

  // ========== P3 满意度趋势预测 ==========
  const p3Data = p3.data || []
  const hasForecastP3 = p3Data.some(r => r.is_forecast === 1)

  if (hasForecastP3) {
    const p3Months = p3Data.map(r => r.month)
    const lastHistIdxP3 = p3Data.reduce((acc, r, i) => r.is_forecast === 0 ? i : acc, 0)
    const actualScores = p3Data.map(r => r.is_forecast === 0 ? r.actual_score : null)
    const forecastLineP3 = p3Data.map((r, i) => i >= lastHistIdxP3 ? r.predicted_score : null)

    init(c3.value, {
      tooltip:{trigger:'axis'}, legend:{data:['实际满意度','预测趋势'],top:5},
      grid:{left:45,right:20,top:35,bottom:30,containLabel:true},
      xAxis:{type:'category',data:p3Months,axisLabel:{fontSize:9,color:'#94A3B8'}},
      yAxis:{type:'value',min:3,max:5,splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}}},
      series:[
        { name:'实际满意度',type:'line',smooth:true,data:actualScores,
          itemStyle:{color:'#10B981'},areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'rgba(16,185,129,.3)'},{offset:1,color:'rgba(16,185,129,.02)'}])} },
        { name:'预测趋势',type:'line',smooth:true,data:forecastLineP3,
          lineStyle:{type:'dashed',color:'#F59E0B',width:2},itemStyle:{color:'#F59E0B'},
          areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'rgba(245,158,11,.15)'},{offset:1,color:'rgba(245,158,11,.02)'}])} }
      ]
    })
  } else {
    // 回退
    const sMonths = p3Data.map(r=>r.month)
    const sScores = p3Data.map(r=>r.actual_score || r.avg_score || 0)
    const lastScore = sScores[sScores.length-1] || 4
    const sPredMonths = []; const sPredScores = []
    if (sMonths.length) {
      for (let i = 1; i <= 3; i++) {
        const [y,m] = sMonths[sMonths.length-1].split('-').map(Number)
        const nm = m+i>12?m+i-12:m+i; const ny = m+i>12?y+1:y
        sPredMonths.push(`${ny}-${String(nm).padStart(2,'0')}`)
        sPredScores.push(Math.min(5, +(lastScore + 0.02*i).toFixed(2)))
      }
    }
    init(c3.value, {
      tooltip:{trigger:'axis'}, legend:{data:['实际满意度','预测趋势'],top:5},
      grid:{left:45,right:20,top:35,bottom:30,containLabel:true},
      xAxis:{type:'category',data:[...sMonths,...sPredMonths],axisLabel:{fontSize:9,color:'#94A3B8'}},
      yAxis:{type:'value',min:3,max:5,splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}}},
      series:[
        { name:'实际满意度',type:'line',smooth:true,data:[...sScores,...Array(3).fill(null)],
          itemStyle:{color:'#10B981'},areaStyle:{color:new echarts.graphic.LinearGradient(0,0,0,1,[{offset:0,color:'rgba(16,185,129,.3)'},{offset:1,color:'rgba(16,185,129,.02)'}])} },
        { name:'预测趋势',type:'line',smooth:true,data:[...Array(sScores.length-1).fill(null),sScores[sScores.length-1],...sPredScores],
          lineStyle:{type:'dashed',color:'#F59E0B'},itemStyle:{color:'#F59E0B'} }
      ]
    })
  }

  // ========== P4 高峰时段预测 ==========
  const p4Data = p4.data || []
  const hasPeak = p4Data.some(r => r.is_peak !== undefined && r.is_peak !== null)

  if (hasPeak) {
    const hours = p4Data.map(r => `${r.hour}时`)
    const actualArr = p4Data.map(r => r.actual_count)
    const predictedArr = p4Data.map(r => r.predicted_count)
    const peakFlags = p4Data.map(r => r.is_peak)

    init(c4.value, {
      tooltip:{trigger:'axis'}, legend:{data:['实际工单量','预测工单量'],top:5},
      grid:{left:45,right:20,top:35,bottom:30,containLabel:true},
      xAxis:{type:'category',data:hours,axisLabel:{fontSize:10,color:'#94A3B8'}},
      yAxis:{type:'value',splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}}},
      series:[
        { name:'实际工单量',type:'bar',data:actualArr,
          itemStyle:{color:p => peakFlags[p.dataIndex] ? '#EF4444' : '#3B82F6', borderRadius:[3,3,0,0]},
          barGap:'10%' },
        { name:'预测工单量',type:'bar',data:predictedArr,
          itemStyle:{color:p => peakFlags[p.dataIndex] ? 'rgba(239,68,68,.4)' : 'rgba(59,130,246,.4)', borderRadius:[3,3,0,0]} }
      ]
    })
  } else {
    // 回退
    init(c4.value, {
      tooltip:{trigger:'axis'}, grid:{left:45,right:20,top:10,bottom:30,containLabel:true},
      xAxis:{type:'category',data:p4Data.map(r=>`${r.hour}时`),axisLabel:{fontSize:10,color:'#94A3B8'}},
      yAxis:{type:'value',splitLine:{lineStyle:{color:'rgba(59,130,246,.1)'}}},
      series:[{type:'bar',data:p4Data.map(r=>r.actual_count || r.count),
        itemStyle:{color:p => { const maxV = Math.max(...p4Data.map(r=>r.actual_count||r.count||0),1); return p.value > maxV*0.7 ? '#EF4444' : '#3B82F6' }, borderRadius:[3,3,0,0]}}]
    })
  }
  requestAnimationFrame(onResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', onResize)
  clearInterval(timer)
  charts.forEach(c=>c.dispose())
})
</script>

<style scoped>
@media (max-width: 1600px), (max-height: 900px) {
  .predict-screen .screen-body {
    padding: 8px 10px;
    gap: 8px;
  }

  .predict-screen .screen-body > .screen-row {
    gap: 8px;
  }

  .predict-screen .screen-panel {
    padding: 8px 10px;
  }

  .predict-screen .screen-row:nth-child(1),
  .predict-screen .screen-row:nth-child(2) {
    flex: 1 !important;
    min-height: 0;
  }

  .predict-screen .screen-row:last-child {
    flex: 0 0 102px !important;
    min-height: 102px;
  }

  .predict-screen .screen-row:last-child .metrics-content {
    align-items: flex-start !important;
    justify-content: flex-start !important;
    padding-top: 2px;
    overflow: hidden;
  }

  .predict-screen .screen-row:last-child .metrics-card {
    min-width: 88px !important;
    padding: 2px 6px !important;
  }

  .predict-screen .screen-row:last-child .metrics-card .num {
    font-size: 13px !important;
    line-height: 1.1;
  }

  .predict-screen .screen-row:last-child .metrics-card .label {
    font-size: 9px !important;
    margin-top: 2px;
    line-height: 1.05;
  }
}
</style>
