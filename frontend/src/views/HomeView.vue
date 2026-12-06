<template>
  <!-- Strona główna w dwóch wariantach (przełącznik w stopce) -->
  <HomeTiles v-if="settings.variants.home === 'A'" />
  <HomeWizard v-else />
</template>

<script setup>
import { settings } from '@/settings'
import HomeTiles from '@/components/HomeTiles.vue'
import HomeWizard from '@/components/HomeWizard.vue'
</script>
