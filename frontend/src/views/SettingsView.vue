<template>
  <!-- CR20: ustawienia interfejsu (zapisywane na tym urządzeniu) -->
  <div class="settings-view">
    <h2>Ustawienia</h2>
    <p class="note">Zmiany działają od razu i są zapamiętywane na tym urządzeniu.</p>

    <div class="panel">
      <label class="row">
        <span class="text">
          <strong>Dźwięki</strong>
          <small>Krótki sygnał po ruchu przeciwnika i na końcu partii.</small>
        </span>
        <input v-model="settings.soundOn" type="checkbox" />
      </label>

      <label class="row">
        <span class="text">
          <strong>Animacje</strong>
          <small>Przesuwanie bierek i płynne przejścia. Wyłącz, jeśli rozpraszają.</small>
        </span>
        <input v-model="settings.animationsOn" type="checkbox" />
      </label>

      <div class="row">
        <span class="text">
          <strong>Rozmiar elementów</strong>
          <small>Większe napisy, przyciski i plansza.</small>
        </span>
        <span class="choice">
          <button :class="{ active: !settings.largeUi }" @click="settings.largeUi = false">Normalny</button>
          <button :class="{ active: settings.largeUi }" @click="settings.largeUi = true">Duży</button>
        </span>
      </div>

      <label class="row">
        <span class="text">
          <strong>Wycisz czat</strong>
          <small>Ukrywa wiadomości od innych graczy w trakcie gry i czat ogólny.</small>
        </span>
        <input v-model="settings.chatMuted" type="checkbox" />
      </label>
    </div>
  </div>
</template>

<script setup>
import { settings } from '@/settings'
</script>

<style scoped>
.settings-view {
  max-width: 600px;
  margin: 0 auto;
  padding: 16px;
}

.note {
  color: #666;
}

.panel {
  border: 1px solid #4caf50;
  border-radius: 6px;
  background: #f1f8f1;
  text-align: left;
}

.row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 16px;
  border-bottom: 1px solid #d7ead8;
  cursor: pointer;
}

.row:last-child {
  border-bottom: none;
}

.text {
  display: flex;
  flex-direction: column;
  gap: 4px;
  color: #333;
}

.text small {
  color: #666;
}

input[type='checkbox'] {
  width: 22px;
  height: 22px;
  accent-color: #4caf50;
  cursor: pointer;
}

.choice {
  display: flex;
  gap: 6px;
}

.choice button {
  padding: 6px 12px;
  background: #fff;
  color: #2e7d32;
  border: 1px solid #4caf50;
  border-radius: 6px;
  cursor: pointer;
}

.choice button.active {
  background: #4caf50;
  color: #fff;
}
</style>
