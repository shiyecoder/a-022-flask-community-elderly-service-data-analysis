<template>
  <el-container style="height: 100vh">
    <el-aside :width="isCollapse ? '64px' : '220px'" style="transition: width .3s; background: #1F2937;">
      <div class="logo-area">
        <img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%233B82F6'%3E%3Cpath d='M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5'/%3E%3C/svg%3E" style="width:28px;height:28px" />
        <span v-show="!isCollapse" class="logo-text">养老服务系统</span>
      </div>
      <el-menu :default-active="$route.path" router :collapse="isCollapse"
        background-color="#1F2937" text-color="#9CA3AF" active-text-color="#3B82F6"
        style="border-right: none">
        <el-menu-item index="/dashboard"><el-icon><DataAnalysis /></el-icon><span>首页概览</span></el-menu-item>
        <el-sub-menu index="base">
          <template #title><el-icon><OfficeBuilding /></el-icon><span>基础数据</span></template>
          <el-menu-item index="/community">社区管理</el-menu-item>
          <el-menu-item index="/elder">老人管理</el-menu-item>
          <el-menu-item index="/staff">服务人员</el-menu-item>
          <el-menu-item index="/service-item">服务项目</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="service">
          <template #title><el-icon><List /></el-icon><span>服务管理</span></template>
          <el-menu-item index="/order">服务工单</el-menu-item>
          <el-menu-item index="/evaluation">服务评价</el-menu-item>
          <el-menu-item index="/cost">费用结算</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="health">
          <template #title><el-icon><FirstAidKit /></el-icon><span>健康管理</span></template>
          <el-menu-item index="/health-record">健康档案</el-menu-item>
          <el-menu-item index="/health-monitor">健康监测</el-menu-item>
          <el-menu-item index="/alert">告警记录</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="act">
          <template #title><el-icon><Calendar /></el-icon><span>活动管理</span></template>
          <el-menu-item index="/activity">活动信息</el-menu-item>
          <el-menu-item index="/activity-record">参与记录</el-menu-item>
        </el-sub-menu>
        <el-sub-menu index="screen">
          <template #title><el-icon><Monitor /></el-icon><span>数据大屏</span></template>
          <el-menu-item @click="openScreen('/screen/overview')">综合概览</el-menu-item>
          <el-menu-item @click="openScreen('/screen/realtime')">实时监控</el-menu-item>
          <el-menu-item @click="openScreen('/screen/predict')">预测分析</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="background:#fff;display:flex;align-items:center;justify-content:space-between;box-shadow:0 1px 4px rgba(0,0,0,.06);padding:0 20px;height:56px">
        <div style="display:flex;align-items:center;gap:12px">
          <el-icon style="cursor:pointer;font-size:20px" @click="isCollapse=!isCollapse"><Fold v-if="!isCollapse"/><Expand v-else/></el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item>首页</el-breadcrumb-item>
            <el-breadcrumb-item>{{ $route.meta.title }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <el-dropdown @command="handleCommand">
          <span style="cursor:pointer;display:flex;align-items:center;gap:8px;color:#374151">
            <el-avatar :size="32" :src="user.avatar || ''" style="background:#3B82F6">{{ (user.nickname || user.username || 'U')[0] }}</el-avatar>
            <span>{{ user.nickname || user.username }}</span>
            <el-icon><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>
      <el-main style="background: var(--bg-page); overflow-y: auto;">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const isCollapse = ref(false)
const user = computed(() => {
  try { return JSON.parse(localStorage.getItem('user') || '{}') } catch { return {} }
})
const handleCommand = (cmd) => {
  if (cmd === 'logout') {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    router.push('/login')
  }
}
const openScreen = (path) => { window.open(router.resolve(path).href, '_blank') }
</script>

<style scoped>
.logo-area {
  height: 56px; display: flex; align-items: center; justify-content: center; gap: 10px;
  border-bottom: 1px solid #374151;
}
.logo-text { color: #F9FAFB; font-size: 16px; font-weight: 600; white-space: nowrap; }
:deep(.el-menu-item.is-active) { background-color: rgba(59,130,246,.15) !important; }
</style>
