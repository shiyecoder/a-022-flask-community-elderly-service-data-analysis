<template>
  <div class="auth-page">
    <div class="auth-bg-pattern"></div>
    <div class="auth-container">
      <div class="auth-left">
        <div class="auth-left-content">
          <div class="brand-icon">
            <svg viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
              <rect width="48" height="48" rx="12" fill="rgba(255,255,255,0.15)"/>
              <path d="M24 10L12 17v14l12 7 12-7V17L24 10z" stroke="white" stroke-width="2" fill="none"/>
              <circle cx="24" cy="24" r="5" fill="white" opacity="0.9"/>
            </svg>
          </div>
          <h1>社区养老服务<br/>数据分析系统</h1>
          <p class="auth-desc">基于 Spark + Kafka 构建的智慧养老数据分析平台，<br/>为社区养老服务提供数据驱动的决策支持</p>
          <div class="auth-features">
            <div class="feature-item"><span class="dot"></span>离线数据分析</div>
            <div class="feature-item"><span class="dot"></span>实时监控告警</div>
            <div class="feature-item"><span class="dot"></span>智能预测分析</div>
            <div class="feature-item"><span class="dot"></span>可视化数据大屏</div>
          </div>
        </div>
      </div>
      <div class="auth-right">
        <div class="auth-form-wrapper">
          <h2>欢迎回来</h2>
          <p class="form-subtitle">请输入您的账号信息登录系统</p>
          <el-form ref="formRef" :model="form" :rules="rules" size="large" @keyup.enter="handleLogin">
            <el-form-item prop="username">
              <el-input v-model="form.username" placeholder="请输入用户名" prefix-icon="User" />
            </el-form-item>
            <el-form-item prop="password">
              <el-input v-model="form.password" type="password" placeholder="请输入密码" prefix-icon="Lock" show-password />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="loading" style="width:100%;height:44px;font-size:15px" @click="handleLogin">登 录</el-button>
            </el-form-item>
          </el-form>
          <div class="auth-footer">
            还没有账号？<router-link to="/register">立即注册</router-link>
          </div>
          <div class="demo-account">
            <el-divider>演示账号</el-divider>
            <div style="text-align:center;color:#6B7280;font-size:13px">admin / admin123</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { login } from '@/api'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const form = ref({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = () => {
  formRef.value?.validate(async valid => {
    if (!valid) return
    loading.value = true
    try {
      const res = await login(form.value)
      localStorage.setItem('token', res.data.token)
      localStorage.setItem('user', JSON.stringify(res.data.user))
      ElMessage.success('登录成功')
      router.push('/dashboard')
    } catch (e) { /* handled by interceptor */ }
    finally { loading.value = false }
  })
}
</script>

<style scoped lang="scss">
.auth-page {
  height: 100vh; display: flex; align-items: center; justify-content: center;
  background: #F0F2F5; position: relative; overflow: hidden;
}
.auth-bg-pattern {
  position: absolute; inset: 0;
  background: radial-gradient(circle at 20% 50%, rgba(37,99,235,0.04) 0%, transparent 50%),
              radial-gradient(circle at 80% 20%, rgba(16,185,129,0.04) 0%, transparent 50%);
}
.auth-container {
  display: flex; width: 900px; min-height: 520px; background: #fff;
  border-radius: 16px; box-shadow: 0 20px 60px rgba(0,0,0,0.08); overflow: hidden;
  position: relative; z-index: 1;
}
.auth-left {
  width: 400px; background: linear-gradient(135deg, #1E3A5F 0%, #2563EB 100%);
  padding: 48px 36px; display: flex; align-items: center; color: #fff;
}
.auth-left-content { h1 { font-size: 26px; line-height: 1.4; margin: 20px 0 12px; font-weight: 700; } }
.auth-desc { font-size: 13px; color: rgba(255,255,255,.7); line-height: 1.8; }
.brand-icon svg { width: 48px; height: 48px; }
.auth-features { margin-top: 32px; display: flex; flex-direction: column; gap: 12px; }
.feature-item {
  display: flex; align-items: center; gap: 10px; font-size: 13px; color: rgba(255,255,255,.85);
  .dot { width: 6px; height: 6px; border-radius: 50%; background: #60A5FA; }
}
.auth-right {
  flex: 1; display: flex; align-items: center; justify-content: center; padding: 48px 40px;
}
.auth-form-wrapper {
  width: 100%;
  h2 { font-size: 24px; color: #111827; margin-bottom: 6px; }
  .form-subtitle { color: #6B7280; font-size: 14px; margin-bottom: 28px; }
}
.auth-footer {
  text-align: center; font-size: 14px; color: #6B7280; margin-top: -8px;
  a { color: #2563EB; text-decoration: none; font-weight: 500; &:hover { text-decoration: underline; } }
}
.demo-account { margin-top: 20px; }
:deep(.el-input__wrapper) { border-radius: 8px; }
</style>
