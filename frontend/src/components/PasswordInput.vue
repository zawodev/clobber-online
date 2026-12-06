<template>
  <!-- Pole hasła z przyciskiem "Pokaż / Ukryj" (CR02) -->
  <div class="password-input">
    <input
      :value="modelValue"
      :type="visible ? 'text' : 'password'"
      :autocomplete="autocomplete"
      required
      @input="$emit('update:modelValue', $event.target.value)"
    />
    <button type="button" class="toggle" @click="visible = !visible">
      {{ visible ? 'Ukryj' : 'Pokaż' }}
    </button>
  </div>
</template>

<script setup>
/* global defineProps, defineEmits */
import { ref } from 'vue'

defineProps({
  modelValue: { type: String, default: '' },
  autocomplete: { type: String, default: 'current-password' },
})
defineEmits(['update:modelValue'])
const visible = ref(false)
</script>

<style scoped>
.password-input {
  display: flex;
  gap: 6px;
}

.password-input input {
  flex: 1;
  min-width: 0;
  padding: 8px;
  box-sizing: border-box;
  border-radius: 4px;
  border: 1px solid #ccc;
}

.toggle {
  width: auto !important;
  margin: 0 !important;
  padding: 0 10px !important;
  background: #fff !important;
  color: #3498db !important;
  border: 1px solid #3498db !important;
  border-radius: 4px;
  font-weight: normal !important;
  cursor: pointer;
}

.toggle:hover {
  background: #eaf4fb !important;
}
</style>
