/**
 * ECharts 深色科技主题配置
 * 适用于数据可视化大屏页面, 统一配色方案
 */

// 全局配色方案
export const SCREEN_COLORS = [
  '#3B82F6', '#10B981', '#06B6D4', '#6366F1',
  '#14B8A6', '#0EA5E9', '#2563EB', '#059669'
]

// 告警级别颜色
export const ALERT_COLORS = {
  '一般': '#10B981',
  '严重': '#F59E0B',
  '紧急': '#EF4444'
}

// 工单状态颜色
export const STATUS_COLORS = {
  '待接单': '#F59E0B',
  '进行中': '#3B82F6',
  '已完成': '#10B981',
  '已取消': '#6B7280',
  '已评价': '#06B6D4'
}

// 风险等级颜色
export const RISK_COLORS = {
  '低风险': '#10B981',
  '中风险': '#F59E0B',
  '高风险': '#EF4444'
}

// 深色主题的基础样式 — 覆盖 ECharts 默认文字颜色
export const darkBaseOption = {
  textStyle: { color: '#94A3B8' },
  legend: { textStyle: { color: '#94A3B8' } }
}

// 坐标轴通用样式
export const darkAxisStyle = {
  axisLabel: { color: '#94A3B8', fontSize: 10 },
  axisLine: { lineStyle: { color: 'rgba(59,130,246,.2)' } },
  splitLine: { lineStyle: { color: 'rgba(59,130,246,.1)' } }
}

// 渐变柱状图样式生成器
export function gradientBarStyle(topColor = '#3B82F6', bottomColor = '#06B6D4') {
  // 需在组件中配合 echarts 使用：
  // import * as echarts from 'echarts'
  // itemStyle: { color: new echarts.graphic.LinearGradient(...) }
  return {
    topColor,
    bottomColor,
    borderRadius: [3, 3, 0, 0]
  }
}

// 面积折线图渐变配色
export function areaGradient(baseColor, opacity = 0.3) {
  return {
    color: baseColor,
    areaTopOpacity: opacity,
    areaBottomOpacity: 0.02
  }
}

/**
 * 创建标准的大屏 ECharts 实例并应用深色主题
 * @param {HTMLElement} el - 图表容器 DOM 元素
 * @param {Object} option - ECharts 配置项
 * @param {import('echarts')} echarts - echarts 模块引用
 * @returns {import('echarts').ECharts} 图表实例
 */
export function initScreenChart(el, option, echarts) {
  const chart = echarts.init(el)
  chart.setOption({ ...darkBaseOption, ...option })
  return chart
}
