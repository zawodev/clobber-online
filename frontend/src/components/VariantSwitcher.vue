<template>
  <!-- Ledwo widoczne przełączniki wariantów A/B (do badań użyteczności) -->
  <div class="variant-switcher">
    <span>Wersje UI:</span>
    <span v-for="item in items" :key="item.key" class="group">
      {{ item.label }}
      <button
        v-for="v in ['A', 'B']"
        :key="v"
        type="button"
        :class="{ active: settings.variants[item.key] === v }"
        @click="settings.variants[item.key] = v"
      >{{ v }}</button>
    </span>
  </div>
</template>

<script setup>
import { settings } from '@/settings'

const items = [
  { key: 'auth', label: 'logowanie' },
  { key: 'home', label: 'strona główna' },
  { key: 'game', label: 'gra' },
]
</script>

<style scoped>
.variant-switcher {
  margin-top: 6px;
  font-size: 0.7rem;
  color: #aaa;
  opacity: 0.6;
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 12px;
}

.variant-switcher:hover {
  opacity: 1;
}

.group button {
  margin-left: 2px;
  padding: 0 5px;
  font-size: 0.7rem;
  background: transparent;
  color: #aaa;
  border: 1px solid #ccc;
  border-radius: 3px;
  cursor: pointer;
}

.group button.active {
  background: #ccc;
  color: #fff;
}
</style>
