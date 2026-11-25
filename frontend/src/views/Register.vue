<template>
  <div class="auth-page">
    <div class="auth-bg-pattern"></div>
    <div class="auth-container">
      <div class="auth-left">
        <div class="auth-left-content">
          <div class="brand-icon">
            <svg viewBox="0 0 48 48" fill="none"><rect width="48" height="48" rx="12" fill="rgba(255,255,255,0.15)"/><path d="M24 10L12 17v14l12 7 12-7V17L24 10z" stroke="white" stroke-width="2" fill="none"/><circle cx="24" cy="24" r="5" fill="white" opacity="0.9"/></svg>
          </div>
          <h1>社区养老服务<br/>数据分析系统</h1>
          <p class="auth-desc">注册账号后即可使用系统全部功能<br/>包括数据管理、分析报表和可视化大屏</p>
        </div>
      </div>
      <div class="auth-right">
        <div class="auth-form-wrapper">
          <h2>创建账号</h2>
          <p class="form-subtitle">填写以下信息完成注册</p>
          <el-form ref="formRef" :model="form" :rules="rules" size="large" @keyup.enter="handleRegister">
            <el-form-item prop="username">
              <el-input v-model="form.username" placeholder="设置用户名 (3-20位)" prefix-icon="User" />
            </el-form-item>
            <el-form-item prop="nickname">
              <el-input v-model="form.nickname" placeholder="昵称 (选填)" prefix-icon="Postcard" />
            </el-form-item>
            <el-form-item prop="password">
              <el-input v-model="form.password" type="password" placeholder="设置密码 (至少6位)" prefix-icon="Lock" show-password />
            </el-form-item>
            <el-form-item prop="confirmPassword">
              <el-input v-model="form.confirmPassword" type="password" placeholder="确认密码" prefix-icon="Lock" show-password />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="loading" style="width:100%;height:44px;font-size:15px" @click="handleRegister">注 册</el-button>
            </el-form-item>
          </el-form>
          <div class="auth-footer">已有账号？<router-link to="/login">返回登录</router-link></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register } from '@/api'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const form = ref({ username: '', nickname: '', password: '', confirmPassword: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }, { min: 3, max: 20, message: '3-20位', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }, { min: 6, message: '至少6位', trigger: 'blur' }],
  confirmPassword: [{ required: true, message: '请确认密码', trigger: 'blur' }, {
    validator: (_, v, cb) => v === form.value.password ? cb() : cb(new Error('两次密码不一致')), trigger: 'blur'
  }]
}
const handleRegister = () => {
  formRef.value?.validate(async valid => {
    if (!valid) return
    loading.value = true
    try {
      const res = await register(form.value)
      localStorage.setItem('token', res.data.token)
      localStorage.setItem('user', JSON.stringify(res.data.user))
      ElMessage.success('注册成功')
      router.push('/dashboard')
    } catch (e) {}
    finally { loading.value = false }
  })
}
</script>

<style scoped lang="scss">
.auth-page { height:100vh;display:flex;align-items:center;justify-content:center;background:#F0F2F5;position:relative;overflow:hidden }
.auth-bg-pattern { position:absolute;inset:0;background:radial-gradient(circle at 20% 50%,rgba(37,99,235,.04) 0%,transparent 50%),radial-gradient(circle at 80% 20%,rgba(16,185,129,.04) 0%,transparent 50%) }
.auth-container { display:flex;width:900px;min-height:560px;background:#fff;border-radius:16px;box-shadow:0 20px 60px rgba(0,0,0,.08);overflow:hidden;position:relative;z-index:1 }
.auth-left { width:400px;background:linear-gradient(135deg,#1E3A5F 0%,#2563EB 100%);padding:48px 36px;display:flex;align-items:center;color:#fff }
.auth-left-content { h1 { font-size:26px;line-height:1.4;margin:20px 0 12px;font-weight:700 } }
.auth-desc { font-size:13px;color:rgba(255,255,255,.7);line-height:1.8 }
.brand-icon svg { width:48px;height:48px }
.auth-right { flex:1;display:flex;align-items:center;justify-content:center;padding:48px 40px }
.auth-form-wrapper { width:100%; h2{font-size:24px;color:#111827;margin-bottom:6px} .form-subtitle{color:#6B7280;font-size:14px;margin-bottom:28px} }
.auth-footer { text-align:center;font-size:14px;color:#6B7280;margin-top:-8px; a{color:#2563EB;text-decoration:none;font-weight:500;&:hover{text-decoration:underline}} }
:deep(.el-input__wrapper) { border-radius:8px }
</style>
