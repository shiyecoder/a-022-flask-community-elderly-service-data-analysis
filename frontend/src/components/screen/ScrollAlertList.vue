<template>
  <div class="scroll-list">
    <div class="scroll-item" v-for="(a, idx) in list" :key="idx">
      <span :style="{ color: levelColor(a.alert_level) }">【{{ a.alert_level }}】</span>
      <span>{{ a.elder_name || a.name }} - {{ a.alert_type }}</span>
      <span style="color:#64748B;font-size:11px">{{ (a.alert_time || '').slice(5, 16) }}</span>
    </div>
    <div v-if="!list.length" style="text-align:center;color:#475569;padding:20px">
      {{ emptyText }}
    </div>
  </div>
</template>

<script setup>
import { ALERT_COLORS } from '@/utils/echarts-theme'

defineProps({
  list: { type: Array, default: () => [] },
  emptyText: { type: String, default: '暂无告警' }
})

const levelColor = l => ALERT_COLORS[l] || '#94A3B8'
</script>
