<template>
  <!-- Rozwijana sekcja: strzałka w prawo (zwinięta) obraca się w dół (rozwinięta) -->
  <details class="collapsible">
    <summary>
      <svg class="arrow" viewBox="0 0 1024 1024" aria-hidden="true">
        <path fill="currentColor"
          d="M338.752 104.704a64 64 0 000 90.496l316.8 316.8-316.8 316.8a64 64 0 0090.496 90.496l362.048-362.048a64 64 0 000-90.496L429.248 104.704a64 64 0 00-90.496 0z" />
      </svg>
      <span>{{ title }}</span>
    </summary>
    <slot />
  </details>
</template>

<script setup>
/* global defineProps */
defineProps({ title: { type: String, required: true } })
</script>

<style scoped>
.collapsible {
  text-align: left;
}

summary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
  color: #2e7d32;
  font-size: 1.2rem;
  font-weight: bold;
  cursor: pointer;
  list-style: none;
}

summary::-webkit-details-marker {
  display: none;
}

.arrow {
  width: 0.9em;
  height: 0.9em;
  transition: transform 0.2s ease;
}

.collapsible[open] > summary .arrow {
  transform: rotate(90deg);
}
</style>
