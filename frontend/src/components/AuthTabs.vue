<template>
  <!-- Wariant A ekranu wejścia: dwie wyraźne zakładki zamiast małego linku (CR04) -->
  <div class="auth-tabs">
    <router-link to="/" class="tab" :class="{ active: active === 'login' }">Zaloguj się</router-link>
    <router-link to="/register" class="tab" :class="{ active: active === 'register' }">Załóż konto</router-link>
  </div>
</template>

<script setup>
/* global defineProps */
defineProps({ active: { type: String, required: true } })
</script>

<style scoped>
.auth-tabs {
  display: flex;
  width: 340px;
  margin: 40px auto 0;
  border-radius: 8px 8px 0 0;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.tab {
  flex: 1;
  padding: 14px 0;
  background: #e9eef2;
  color: #555;
  font-weight: bold;
  font-size: 1.05rem;
  text-decoration: none;
}

.tab:hover {
  background: #dde6ec;
  text-decoration: none;
}

.tab.active {
  background: #3498db;
  color: #fff;
}
</style>
