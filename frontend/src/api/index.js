import request from '@/utils/request'

// Auth
export const login = data => request.post('/auth/login', data)
export const register = data => request.post('/auth/register', data)
export const getProfile = () => request.get('/auth/profile')
export const updateProfile = data => request.put('/auth/profile', data)

// Upload
export const uploadUrl = '/api/upload'

// Overview / Dashboard
export const getOverview = () => request.get('/overview')
export const getDashboardOrderTrend = () => request.get('/dashboard/order-trend')
export const getDashboardServiceType = () => request.get('/dashboard/service-type-pie')
export const getDashboardCommunityElder = () => request.get('/dashboard/community-elder')
export const getDashboardAlertLevel = () => request.get('/dashboard/alert-level')
export const getDashboardCostMonthly = () => request.get('/dashboard/cost-monthly')
export const getDashboardOrderStatus = () => request.get('/dashboard/order-status')

// Generic CRUD helper
const crud = (prefix) => ({
  list: params => request.get(`/${prefix}`, { params }),
  detail: id => request.get(`/${prefix}/${id}`),
  add: data => request.post(`/${prefix}`, data),
  update: (id, data) => request.put(`/${prefix}/${id}`, data),
  del: id => request.delete(`/${prefix}/${id}`),
})

export const communityApi = { ...crud('community'), all: () => request.get('/community/all') }
export const elderApi = crud('elder')
export const staffApi = crud('staff')
export const serviceItemApi = crud('service-item')
export const orderApi = crud('order')
export const evaluationApi = crud('evaluation')
export const healthRecordApi = crud('health-record')
export const healthMonitorApi = crud('health-monitor')
export const activityApi = crud('activity')
export const activityRecordApi = crud('activity-record')
export const alertApi = crud('alert')
export const costApi = crud('cost')

// 大屏 API
export const screenApi = {
  overviewStats: () => request.get('/screen/overview-stats'),
  L1: () => request.get('/screen/L1'), L2: () => request.get('/screen/L2'),
  L3: () => request.get('/screen/L3'), L4: () => request.get('/screen/L4'),
  L5: () => request.get('/screen/L5'), L6: () => request.get('/screen/L6'),
  L7: () => request.get('/screen/L7'), L8: () => request.get('/screen/L8'),
  L9: () => request.get('/screen/L9'),
  R1: () => request.get('/screen/R1'), R2: () => request.get('/screen/R2'),
  R3: () => request.get('/screen/R3'), R4: () => request.get('/screen/R4'),
  R5: () => request.get('/screen/R5'), R6: () => request.get('/screen/R6'),
  P1: () => request.get('/screen/P1'), P2: () => request.get('/screen/P2'),
  P3: () => request.get('/screen/P3'), P4: () => request.get('/screen/P4'),
  modelMetrics: () => request.get('/screen/model-metrics'),
}
