import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', name: 'Login', component: () => import('@/views/Login.vue'), meta: { title: '登录' } },
  { path: '/register', name: 'Register', component: () => import('@/views/Register.vue'), meta: { title: '注册' } },
  {
    path: '/', component: () => import('@/layout/AdminLayout.vue'), redirect: '/dashboard',
    children: [
      { path: 'dashboard', name: 'Dashboard', component: () => import('@/views/Dashboard.vue'), meta: { title: '首页' } },
      { path: 'community', name: 'Community', component: () => import('@/views/CommunityList.vue'), meta: { title: '社区管理' } },
      { path: 'elder', name: 'Elder', component: () => import('@/views/ElderList.vue'), meta: { title: '老人管理' } },
      { path: 'staff', name: 'Staff', component: () => import('@/views/StaffList.vue'), meta: { title: '服务人员' } },
      { path: 'service-item', name: 'ServiceItem', component: () => import('@/views/ServiceItemList.vue'), meta: { title: '服务项目' } },
      { path: 'order', name: 'Order', component: () => import('@/views/OrderList.vue'), meta: { title: '服务工单' } },
      { path: 'evaluation', name: 'Evaluation', component: () => import('@/views/EvaluationList.vue'), meta: { title: '服务评价' } },
      { path: 'health-record', name: 'HealthRecord', component: () => import('@/views/HealthRecordList.vue'), meta: { title: '健康档案' } },
      { path: 'health-monitor', name: 'HealthMonitor', component: () => import('@/views/HealthMonitorList.vue'), meta: { title: '健康监测' } },
      { path: 'activity', name: 'Activity', component: () => import('@/views/ActivityList.vue'), meta: { title: '活动管理' } },
      { path: 'activity-record', name: 'ActivityRecord', component: () => import('@/views/ActivityRecordList.vue'), meta: { title: '活动参与' } },
      { path: 'alert', name: 'Alert', component: () => import('@/views/AlertList.vue'), meta: { title: '告警记录' } },
      { path: 'cost', name: 'Cost', component: () => import('@/views/CostList.vue'), meta: { title: '费用结算' } },
    ]
  },
  { path: '/screen/overview', name: 'ScreenOverview', component: () => import('@/views/screen/OverviewScreen.vue'), meta: { title: '综合概览大屏' } },
  { path: '/screen/realtime', name: 'ScreenRealtime', component: () => import('@/views/screen/RealtimeScreen.vue'), meta: { title: '实时监控大屏' } },
  { path: '/screen/predict', name: 'ScreenPredict', component: () => import('@/views/screen/PredictScreen.vue'), meta: { title: '预测分析大屏' } },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 社区养老服务系统` : '社区养老服务系统'
  const token = localStorage.getItem('token')
  if (!token && to.path !== '/login' && to.path !== '/register' && !to.path.startsWith('/screen')) {
    next('/login')
  } else {
    next()
  }
})

export default router
