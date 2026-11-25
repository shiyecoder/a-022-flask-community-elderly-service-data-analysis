<template>
  <div class="screen-header">
    <a class="screen-back" href="/" target="_self">&lt; 返回管理台</a>
    <span class="screen-title">{{ title }}</span>
    <span class="screen-time">{{ currentTime }}</span>
    <slot name="extra"></slot>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

defineProps({
  title: { type: String, default: '社区养老服务数据分析系统' }
})

const currentTime = ref('')
let timer = null

onMounted(() => {
  const update = () => { currentTime.value = new Date().toLocaleString('zh-CN') }
  update()
  timer = setInterval(update, 1000)
})
onUnmounted(() => { clearInterval(timer) })
</script>
