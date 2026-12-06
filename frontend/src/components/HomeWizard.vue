<template>
  <!-- Wariant B strony głównej: kreator krok po kroku, bez pojęcia "pokój" (CR17) -->
  <div class="wizard">
    <p class="step-count">Krok {{ choice ? 2 : 1 }} z 2</p>

    <template v-if="!choice">
      <h2>Z kim chcesz zagrać?</h2>
      <div class="options">
        <button v-for="o in OPTIONS" :key="o.value" class="option" @click="choice = o.value">
          <strong>{{ o.title }}</strong>
          <span>{{ o.text }}</span>
        </button>
      </div>
    </template>

    <template v-else>
      <div class="panel">
        <template v-if="choice === 'bot'">
          <h2>Gra z komputerem</h2>
          <h3>Jak trudny ma być komputer?</h3>
          <div class="chips">
            <button v-for="l in BOT_LEVELS" :key="l.value" :class="{ active: botLevel === l.value }"
              @click="botLevel = l.value">{{ l.label }}</button>
          </div>
          <h3>Jak duża plansza?</h3>
          <div class="chips">
            <button v-for="s in BOARD_SIZES" :key="s.value" :class="{ active: size === s.value }"
              @click="size = s.value">{{ s.label }}</button>
          </div>
          <button class="main-btn" @click="playVsBot(botLevel, size)">Zaczynamy</button>
        </template>

        <template v-else-if="choice === 'friend'">
          <h2>Gra ze znajomym</h2>
          <template v-if="friends.length">
            <h3>Kogo zapraszasz?</h3>
            <div class="chips wrap">
              <button v-for="f in friends" :key="f.username" :class="{ active: friend === f.username }"
                @click="friend = f.username">{{ f.username }}</button>
            </div>
            <button class="main-btn" :disabled="!friend" @click="createFriendGame(friend, size)">Wyślij zaproszenie</button>
            <p class="or">albo</p>
          </template>
          <p v-else>Nie masz jeszcze znajomych w aplikacji.</p>
          <button class="secondary-btn" @click="createFriendGame('', size)">Utwórz grę i podaj znajomemu kod</button>
        </template>

        <template v-else-if="choice === 'ranked'">
          <h2>Gra rankingowa
            <HelpTip text="Gra z losowym graczem. Wygrana podnosi Twój ranking ELO (poziom umiejętności), przegrana go obniża." />
          </h2>
          <p>Dobierzemy Ci losowego przeciwnika. Plansza 6x6, wynik zmienia Twój ranking.</p>
          <button class="main-btn" @click="quickMatch">Szukaj przeciwnika</button>
        </template>

        <template v-else-if="choice === 'daily'">
          <h2>Wyzwanie dnia</h2>
          <template v-if="daily">
            <h3>{{ daily.title }}</h3>
            <p>{{ daily.description }}</p>
            <button class="main-btn" @click="playChallenge(daily)">Zaczynamy</button>
          </template>
          <p v-else>Ładowanie…</p>
        </template>

        <template v-else-if="choice === 'code'">
          <h2>Mam kod od znajomego</h2>
          <p>Wpisz 6-znakowy kod, który dostałeś od znajomego.</p>
          <input v-model="code" class="code-input" placeholder="np. AB12CD" @keyup.enter="join" />
          <button class="main-btn" :disabled="!code.trim()" @click="join">Dołącz do gry</button>
        </template>
      </div>

      <button class="back-btn" @click="choice = null">Wstecz</button>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import HelpTip from '@/components/HelpTip.vue'
import {
  BOT_LEVELS, BOARD_SIZES, playVsBot, createFriendGame, quickMatch, playChallenge, joinGame,
  loadChallenges, dailyChallenge, loadFriends,
} from '@/gameActions'

const OPTIONS = [
  { value: 'bot', title: 'Z komputerem', text: 'Spokojna partia bez limitu czasu.' },
  { value: 'friend', title: 'Ze znajomym', text: 'Zaproś kogoś, kogo znasz.' },
  { value: 'ranked', title: 'Z losowym graczem', text: 'Gra rankingowa, liczy się do ELO.' },
  { value: 'daily', title: 'Wyzwanie dnia', text: 'Codziennie nowa zagadka z komputerem.' },
  { value: 'code', title: 'Mam kod od znajomego', text: 'Dołącz do gry, którą ktoś utworzył.' },
]

const choice = ref(null)
const botLevel = ref('easy')
const size = ref(6)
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
  } catch { /* brak znajomych */ }
  try {
    daily.value = dailyChallenge(await loadChallenges())
  } catch { /* brak wyzwań */ }
})
</script>

<style scoped>
.wizard {
  max-width: 640px;
  margin: 0 auto;
  padding: 16px;
}

.step-count {
  margin: 0;
  color: #666;
}

.options {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.option {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 4px;
  padding: 18px 20px;
  background: #f1f8f1;
  border: 1px solid #4caf50;
  border-radius: 8px;
  cursor: pointer;
  text-align: left;
}

.option:hover {
  background: #e3f2e4;
}

.option strong {
  color: #2e7d32;
  font-size: 1.25rem;
}

.option span {
  color: #555;
}

.panel {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 20px;
  border: 1px solid #4caf50;
  border-radius: 8px;
  background: #f1f8f1;
  text-align: left;
}

.panel h2,
.panel h3,
.panel p {
  margin: 0;
}

.panel h3 {
  color: #333;
  font-size: 1.05rem;
}

.chips {
  display: flex;
  gap: 6px;
}

.chips.wrap {
  flex-wrap: wrap;
}

.chips button {
  flex: 1;
  padding: 10px;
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

.main-btn {
  padding: 14px;
  background-color: #197b30;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 1.1rem;
  font-weight: bold;
  cursor: pointer;
}

.main-btn:hover:not(:disabled) {
  background-color: #145c24;
}

.main-btn:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.secondary-btn,
.back-btn {
  padding: 10px 18px;
  background-color: #fff;
  color: #2e7d32;
  border: 1px solid #4caf50;
  border-radius: 6px;
  cursor: pointer;
}

.secondary-btn:hover,
.back-btn:hover {
  background-color: #e8f5e9;
}

.back-btn {
  margin-top: 16px;
}

.or {
  text-align: center;
  color: #666;
}

.code-input {
  padding: 10px;
  font-size: 1.1rem;
  border: 1px solid #ccc;
  border-radius: 6px;
  text-transform: uppercase;
}
</style>
