<template>
  <div class="rank-list" style="overflow-y:auto">
    <div class="rank-item" v-for="(r, i) in list" :key="i">
      <span class="rank-num" :class="{ 'top1': i === 0, 'top2': i === 1, 'top3': i === 2 }">{{ i + 1 }}</span>
      <span class="rank-name">{{ r.name }}</span>
      <span class="rank-value">{{ r.order_count }}单 / {{ r.completed }}完</span>
    </div>
    <div v-if="!list.length" style="text-align:center;color:#475569;padding:20px">
      {{ emptyText }}
    </div>
  </div>
</template>

<script setup>
defineProps({
  list: { type: Array, default: () => [] },
  emptyText: { type: String, default: '暂无数据' }
})
</script>
