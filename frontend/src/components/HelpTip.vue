<template>
  <!-- Mała ikona "?" z krótkim wyjaśnieniem pojęcia (CR13, CR14) -->
  <span
    class="help-tip"
    tabindex="0"
    role="button"
    :aria-label="text"
    @mouseenter="open = true"
    @mouseleave="open = false"
    @focus="open = true"
    @blur="open = false"
    @click.stop.prevent="open = !open"
  >?<span v-if="open" class="bubble" :class="`bubble--${align}`">{{ text }}</span></span>
</template>

<script setup>
/* global defineProps */
import { ref } from 'vue'

defineProps({
  text: { type: String, required: true },
  // right: dymek wyrównany do prawej krawędzi (gdy "?" jest przy prawym brzegu strony)
  align: { type: String, default: 'center' },
})
const open = ref(false)
</script>

<style scoped>
.help-tip {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  margin-left: 6px;
  border-radius: 50%;
  background: #e8f5e9;
  border: 1px solid #4caf50;
  color: #2e7d32;
  font-size: 0.75rem;
  font-weight: bold;
  cursor: help;
  vertical-align: middle;
}

.bubble {
  position: absolute;
  bottom: 130%;
  left: 50%;
  transform: translateX(-50%);
  width: 220px;
  padding: 8px 10px;
  background: #2e7d32;
  color: #fff;
  font-size: 0.85rem;
  font-weight: normal;
  line-height: 1.4;
  text-align: left;
  border-radius: 6px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  white-space: normal;
  z-index: 50;
}

.bubble--right {
  left: auto;
  right: -8px;
  transform: none;
}
</style>
