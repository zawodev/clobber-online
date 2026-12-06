<template>
  <!-- Wariant A strony głównej: duże kafle z najważniejszymi akcjami (CR17) -->
  <div class="home-tiles">
    <h2>W co dziś gramy?</h2>
    <div class="tiles">
      <!-- CR19: gra z botem jednym kliknięciem + poziom trudności -->
      <div class="tile">
        <h3>Graj z komputerem</h3>
        <p>Spokojna partia bez limitu czasu. Dobra na naukę.</p>
        <div class="chips">
          <button
            v-for="l in BOT_LEVELS"
            :key="l.value"
            :class="{ active: botLevel === l.value }"
            @click="botLevel = l.value"
          >{{ l.label }}</button>
        </div>
        <button class="main-btn" @click="playVsBot(botLevel, 6)">Zagraj teraz</button>
      </div>

      <!-- CR22: zaproszenie znajomego do partii -->
      <div class="tile">
        <h3>Zagraj ze znajomym</h3>
        <template v-if="friends.length">
          <p>Wybierz znajomego, dostanie zaproszenie do gry.</p>
          <select v-model="friend">
            <option v-for="f in friends" :key="f.username" :value="f.username">{{ f.username }}</option>
          </select>
          <button class="main-btn" @click="createFriendGame(friend)">Zaproś do gry</button>
        </template>
        <template v-else>
          <p>Nie masz jeszcze znajomych. Utwórz grę i podaj znajomemu jej kod.</p>
          <button class="main-btn" @click="createFriendGame('')">Utwórz grę z kodem</button>
        </template>
        <div class="code-row">
          <input v-model="code" placeholder="Mam kod od znajomego" @keyup.enter="join" />
          <button :disabled="!code.trim()" @click="join">Dołącz</button>
        </div>
      </div>

      <!-- CR23: gra rankingowa z losowym przeciwnikiem -->
      <div class="tile">
        <h3>Gra rankingowa
          <HelpTip text="Gra z losowym graczem. Wygrana podnosi Twój ranking ELO (poziom umiejętności), przegrana go obniża." />
        </h3>
        <p>Losowy przeciwnik, plansza 6x6. Wynik zmienia Twój ranking.</p>
        <button class="main-btn" @click="quickMatch">Szukaj przeciwnika</button>
      </div>

      <!-- CR25: wyzwanie dnia -->
      <div class="tile">
        <h3>Wyzwanie dnia</h3>
        <template v-if="daily">
          <p><strong>{{ daily.title }}</strong></p>
          <p class="small">{{ daily.description }}</p>
          <button class="main-btn" @click="playChallenge(daily)">Zagraj wyzwanie</button>
        </template>
        <p v-else class="small">Ładowanie…</p>
      </div>
    </div>

    <CollapsibleSection class="more" title="Więcej opcji">
      <RoomBrowser />
    </CollapsibleSection>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import HelpTip from '@/components/HelpTip.vue'
import RoomBrowser from '@/components/RoomBrowser.vue'
import CollapsibleSection from '@/components/CollapsibleSection.vue'
import {
  BOT_LEVELS, playVsBot, createFriendGame, quickMatch, playChallenge, joinGame,
  loadChallenges, dailyChallenge, loadFriends,
} from '@/gameActions'

const botLevel = ref('easy')
const friends = ref([])
const friend = ref('')
const code = ref('')
const daily = ref(null)

function join() {
  if (code.value.trim()) joinGame(code.value.trim())
}

onMounted(async () => {
  try {
    friends.value = await loadFriends()
    friend.value = friends.value[0]?.username || ''
  } catch { /* brak znajomych */ }
  try {
    daily.value = dailyChallenge(await loadChallenges())
  } catch { /* brak wyzwań */ }
})
</script>

<style scoped>
.home-tiles {
  max-width: 900px;
  margin: 0 auto;
  padding: 16px;
}

.tiles {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
  gap: 16px;
}

.tile {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 20px;
  border: 1px solid #4caf50;
  border-radius: 8px;
  background: #f1f8f1;
  text-align: left;
}

.tile h3 {
  margin: 0;
  color: #2e7d32;
  font-size: 1.3rem;
}

.tile p {
  margin: 0;
  color: #333;
}

.tile p.small {
  color: #555;
  font-size: 0.9rem;
}

.main-btn {
  margin-top: auto;
  padding: 14px;
  background-color: #197b30;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 1.1rem;
  font-weight: bold;
  cursor: pointer;
}

.main-btn:hover {
  background-color: #145c24;
}

.chips {
  display: flex;
  gap: 6px;
}

.chips button {
  flex: 1;
  padding: 8px;
  background: #fff;
  color: #2e7d32;
  border: 1px solid #4caf50;
  border-radius: 6px;
  cursor: pointer;
}

.chips button.active {
  background: #4caf50;
  color: #fff;
}

select,
.code-row input {
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 1rem;
}

.code-row {
  display: flex;
  gap: 6px;
}

.code-row input {
  flex: 1;
  min-width: 0;
}

.code-row button {
  padding: 8px 14px;
  background-color: #4caf50;
  color: #fff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.code-row button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.more {
  margin-top: 24px;
}
</style>
