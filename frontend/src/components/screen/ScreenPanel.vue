<template>
  <div class="screen-panel" :style="panelStyle">
    <div class="panel-title" v-if="title">{{ title }}</div>
    <div class="panel-content" :class="contentClass" ref="contentRef">
      <slot></slot>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  title: { type: String, default: '' },
  flex: { type: [Number, String], default: 1 },
  contentClass: { type: String, default: '' }
})

const contentRef = ref(null)
const panelStyle = { flex: props.flex }

defineExpose({ contentRef })
</script>
