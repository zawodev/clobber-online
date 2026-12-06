<template>
  <div class="challenges-view">
    <h2>Dostępne wyzwania</h2>
    <p class="intro">Wyzwanie to gotowe ułożenie bierek, które rozgrywasz z komputerem.</p>
    <div class="challenges-list">
      <RoomMiniSolo
        v-for="challenge in sorted"
        :key="challenge.id"
        :id="challenge.id"
        :title="challenge.title"
        :description="challenge.description"
        :width="challenge.width"
        :height="challenge.height"
        :player-color="challenge.player_color"
        :daily="daily && challenge.id === daily.id"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import RoomMiniSolo from '@/components/RoomMiniSolo.vue'
import { loadChallenges, dailyChallenge } from '@/gameActions'

const challenges = ref([])
// CR25: wyzwanie dnia na samej górze listy
const daily = computed(() => dailyChallenge(challenges.value))
const sorted = computed(() => {
  if (!daily.value) return challenges.value
  return [daily.value, ...challenges.value.filter(c => c.id !== daily.value.id)]
})

onMounted(async () => {
  try {
    challenges.value = await loadChallenges()
  } catch (err) {
    console.error('Failed to load challenges', err)
  }
})
</script>

<style scoped>
.challenges-view {
  max-width: 1000px;
  margin: 0 auto;
  padding: 24px;
}

.challenges-list {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  justify-content: center;
}

.intro {
  color: #555;
}
</style>