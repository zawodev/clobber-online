<template>
  <div class="profile-view">
    <div class="profile-header">
      <div class="avatar-wrapper" @click="onAvatarClick" :class="{ clickable: isOwn }" :title="isOwn ? 'Kliknij, aby zmienić zdjęcie' : ''">
        <img :src="avatarSrc" alt="Awatar" class="avatar" />
        <input type="file" ref="fileInput" class="avatar-input" @change="uploadAvatar" accept="image/*" />
      </div>
      <h2 class="username">{{ profile.username }}</h2>
      <div class="header-buttons">
        <template v-if="!isOwn">
          <button v-if="!isFriend" @click="inviteFriend" class="invite-btn">➕ Zaproś do znajomych</button>
          <button v-else @click="createFriendGame(profile.username)" class="invite-btn">Zaproś do gry</button>
        </template>
        <template v-else>
          <router-link to="/settings" class="settings-btn">Ustawienia</router-link>
          <button @click="logout" class="logout-btn">Wyloguj</button>
        </template>
      </div>
    </div>

    <!-- CR13: statystyki pogrupowane, z wyjaśnieniem pojęć -->
    <div class="stats">
      <div class="stat stat--main">
        <span class="stat-label">Ranking (ELO)
          <HelpTip text="ELO to poziom umiejętności. Każdy zaczyna od 1000. Wygrana z innym graczem podnosi ranking, przegrana obniża. Gry z komputerem go nie zmieniają." />
        </span>
        <span class="stat-value">{{ profile.elo }}</span>
        <span class="stat-desc">{{ eloLabel }}</span>
      </div>
      <div class="stat">
        <span class="stat-label">Wygrane</span>
        <span class="stat-value">{{ profile.wins }}</span>
      </div>
      <div class="stat">
        <span class="stat-label">Przegrane</span>
        <span class="stat-value">{{ profile.losses }}</span>
      </div>
      <div class="stat">
        <span class="stat-label">Procent wygranych
          <HelpTip align="right" text="Jaka część wszystkich rozegranych partii zakończyła się wygraną. 50% oznacza tyle samo wygranych co przegranych." />
        </span>
        <span class="stat-value">{{ Math.round(profile.winrate) }}%</span>
      </div>
    </div>

    <div class="profile-content">
      <!-- CR26: ranking wśród znajomych -->
      <div class="friends">
        <h3>Ranking znajomych</h3>
        <div v-if="!profile.friends.length" class="no-friends">
          {{ isOwn ? 'Nie masz jeszcze znajomych. Dodaj ich w zakładce Znajomi.' : 'Ten gracz nie ma jeszcze znajomych' }}
        </div>
        <div class="friends-list-wrapper" v-else>
          <ol class="ranking">
            <li v-for="(p, i) in ranking" :key="p.username" class="friend" :class="{ me: p.username === profile.username }">
              <span class="place">{{ i + 1 }}.</span>
              <img :src="p.avatar || require('@/assets/def_profile.png')" class="friend-avatar" />
              <router-link :to="`/profile/${p.username}`">{{ p.username }}</router-link>
              <span class="friend-elo">{{ p.elo }}</span>
              <button v-if="isOwn && p.username !== profile.username" class="small-btn" @click="createFriendGame(p.username)">Zaproś do gry</button>
            </li>
          </ol>
        </div>
      </div>

      <!-- CR28: historia z perspektywy gracza -->
      <div class="history">
        <h3>Historia gier</h3>
        <div class="history-wrapper">
          <ul class="history-list">
            <li v-if="!history.length && !historyLoading" class="no-friends">Brak rozegranych partii.</li>
            <li v-for="item in history" :key="item.id" class="history-item" :class="item.winner === profile.username ? 'won' : 'lost'">
              <span class="result">{{ item.winner === profile.username ? 'Wygrana' : 'Przegrana' }}</span>
              <span>z: <strong>{{ opponentOf(item) }}</strong></span>
              <span v-if="item.elo_delta" class="delta">
                {{ item.winner === profile.username ? '+' : '-' }}{{ item.elo_delta }} ELO
              </span>
              <span class="date">{{ formatDate(item.played_at) }}</span>
            </li>
          </ul>
          <div v-if="historyLoading" class="loading">Ładowanie…</div>
        </div>
        <div class="history-controls">
          <button @click="loadPrevious" :disabled="!prevHistoryUrl || historyLoading">Nowsze</button>
          <button @click="loadNext" :disabled="!nextHistoryUrl || historyLoading">Starsze</button>
        </div>
      </div>
    </div>

    <!-- CR29: zmiana nazwy i hasła -->
    <CollapsibleSection v-if="isOwn" class="account" title="Zmień nazwę użytkownika lub hasło">
      <div class="account-forms">
        <form @submit.prevent="changeUsername">
          <h4>Nazwa użytkownika</h4>
          <input v-model="newUsername" type="text" required />
          <button type="submit">Zmień nazwę</button>
        </form>
        <form @submit.prevent="changePassword">
          <h4>Hasło</h4>
          <label>Obecne hasło</label>
          <PasswordInput v-model="oldPassword" />
          <label>Nowe hasło</label>
          <PasswordInput v-model="newPassword" autocomplete="new-password" />
          <label>Powtórz nowe hasło</label>
          <PasswordInput v-model="newPasswordRepeat" autocomplete="new-password" />
          <button type="submit">Zmień hasło</button>
        </form>
      </div>
      <p v-if="accountMessage" class="account-message">{{ accountMessage }}</p>
    </CollapsibleSection>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '@/api'
import { apiErrorMessage } from '@/apiErrors'
import { clearLogin, setUsername } from '@/auth'
import { createFriendGame } from '@/gameActions'
import HelpTip from '@/components/HelpTip.vue'
import PasswordInput from '@/components/PasswordInput.vue'
import CollapsibleSection from '@/components/CollapsibleSection.vue'

const route = useRoute()
const router = useRouter()
const token = sessionStorage.getItem('token')
if (token) api.defaults.headers.common['Authorization'] = `Token ${token}`

const usernameParam = route.params.username
const myUsername = sessionStorage.getItem('username')
const isOwn = usernameParam === myUsername
const isFriend = ref(false)

const profile = ref({
  id: null, username: '',
  email: '', email_confirmed: false,
  avatar: null, elo: 0,
  wins: 0, losses: 0, winrate: 0,
  friends: []
})

const fileInput = ref(null)
const avatarSrc = computed(() =>
  profile.value.avatar || require('@/assets/def_profile.png')
)

// zwykłymi słowami, co oznacza liczba ELO
const eloLabel = computed(() => {
  const elo = profile.value.elo
  if (elo < 950) return 'Początkujący'
  if (elo < 1100) return 'Średniozaawansowany'
  if (elo < 1250) return 'Zaawansowany'
  return 'Mistrz'
})

// gracz + znajomi posortowani po ELO
const ranking = computed(() =>
  [{ username: profile.value.username, avatar: profile.value.avatar, elo: profile.value.elo }, ...profile.value.friends]
    .sort((a, b) => b.elo - a.elo)
)

function opponentOf(item) {
  const other = item.winner === profile.value.username ? item.loser : item.winner
  return other || 'Komputer'
}

function formatDate(iso) {
  return new Date(iso).toLocaleString('pl-PL', {
    year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit',
  })
}

const newUsername = ref('')
const oldPassword = ref('')
const newPassword = ref('')
const newPasswordRepeat = ref('')
const accountMessage = ref('')

async function changeUsername() {
  accountMessage.value = ''
  try {
    const { data } = await api.post('/users/change-username/', { username: newUsername.value })
    setUsername(data.username)
    window.location.href = `/profile/${data.username}`
  } catch (err) {
    accountMessage.value = apiErrorMessage(err, 'Nie udało się zmienić nazwy.')
  }
}

async function changePassword() {
  accountMessage.value = ''
  if (newPassword.value !== newPasswordRepeat.value) {
    accountMessage.value = 'Nowe hasła nie są takie same.'
    return
  }
  try {
    await api.post('/users/change-password/', { old_password: oldPassword.value, new_password: newPassword.value })
    accountMessage.value = 'Hasło zostało zmienione.'
    oldPassword.value = newPassword.value = newPasswordRepeat.value = ''
  } catch (err) {
    accountMessage.value = apiErrorMessage(err, 'Nie udało się zmienić hasła.')
  }
}

const history = ref([])
const nextHistoryUrl = ref(null)
const prevHistoryUrl = ref(null)
const historyLoading = ref(false)

async function fetchProfile() {
  try {
    const { data } = await api.get(`/users/profile/${usernameParam}/`)
    profile.value = data
    isFriend.value = data.friends.some(f => f.username === myUsername)
    newUsername.value = data.username
    // after profile loads, load first page of history
    fetchHistoryPage()
  }
  catch (err) {
    if (err.response?.status === 404) router.replace('/')
  }
}

async function inviteFriend() {
  try {
    await api.post('/users/friend-request/send/', {
      to_username: usernameParam
    })
    alert(`Wysłano zaproszenie do gracza ${usernameParam}.`)
  }
  catch (err) {
    alert(apiErrorMessage(err, 'Nie udało się wysłać zaproszenia.'))
  }
}

function onAvatarClick() {
  if (isOwn && fileInput.value) fileInput.value.click()
}
async function uploadAvatar(e) {
  const file = e.target.files[0]
  if (!file) return
  const form = new FormData()
  form.append('avatar', file)
  try {
    const { data } = await api.post(
      '/users/avatar/upload/',
      form,
      { headers: { 'Content-Type': 'multipart/form-data' } }
    )
    profile.value.avatar = data.avatar
    window.location.reload(true)
  }
  catch {
    alert('Nie udało się wgrać zdjęcia.')
  }
}

async function fetchHistoryPage(url = null) {
  if (historyLoading.value) return
  historyLoading.value = true

  let res
  if (url) {
    // next/previous links already include limit & offset
    res = await api.get(url, { data: { username: profile.value.username } })
  }
  else {
    res = await api.get('game/history/', {
      params: { username: profile.value.username, limit: 5, offset: 0 },
    })
  }

  history.value = res.data.results
  nextHistoryUrl.value = res.data.next
  prevHistoryUrl.value = res.data.previous
  historyLoading.value = false
}

function loadNext() {
  if (nextHistoryUrl.value) {
    fetchHistoryPage(nextHistoryUrl.value, true)
  }
}
function loadPrevious() {
  if (prevHistoryUrl.value) {
    fetchHistoryPage(prevHistoryUrl.value, true)
  }
}
function logout() {
  clearLogin()
  router.push('/')
  .then(() => {
      window.location.reload();
    });
}

onMounted(fetchProfile)
</script>


<style scoped>
.profile-view {
  max-width: 800px;
  margin: 0 auto;
  padding: 16px;
}

.profile-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.avatar-wrapper {
  position: relative;
}

.avatar-wrapper.clickable {
  cursor: pointer;
}

.avatar {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid #2e7d32;
}

.avatar-input {
  display: none;
}

.username {
  font-size: 1.5rem;
  color: #2e7d32;
}

.profile-content {
  display: flex;
  gap: 32px;
}

.header-buttons {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

.settings-btn {
  padding: 8px 14px;
  border: 1px solid #4caf50;
  border-radius: 6px;
  color: #2e7d32;
  text-decoration: none;
  font-size: 0.95rem;
}

.settings-btn:hover {
  background-color: #e8f5e9;
}

.stats {
  display: grid;
  grid-template-columns: 1.6fr 1fr 1fr 1.4fr;
  gap: 12px;
  margin-bottom: 24px;
}

.stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 14px 8px;
  border: 1px solid #4caf50;
  border-radius: 6px;
  background: #f1f8f1;
}

.stat--main {
  background: #e3f2e4;
}

.stat-label {
  display: flex;
  align-items: center;
  color: #555;
  font-size: 0.9rem;
  white-space: nowrap;
}

.stat-value {
  color: #2e7d32;
  font-size: 1.8rem;
  font-weight: bold;
}

.stat-desc {
  color: #2e7d32;
  font-size: 0.9rem;
}

.history {
  flex: 1;
  text-align: left;
}

.history h3,
.friends h3 {
  margin-top: 0;
}

.ranking {
  list-style: none;
  margin: 0;
  padding: 0;
}

.friend.me {
  background: #e8f5e9;
  border-radius: 6px;
}

.place {
  width: 24px;
  text-align: right;
  color: #666;
}

.friend-elo {
  margin-left: auto;
  font-weight: bold;
  color: #2e7d32;
}

.small-btn {
  padding: 4px 8px;
  background-color: #4caf50;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 0.8rem;
  cursor: pointer;
}

.small-btn:hover {
  background-color: #388e3c;
}

.history-item {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px 12px;
  border-left: 5px solid #ccc;
}

.history-item.won {
  border-left-color: #4caf50;
}

.history-item.lost {
  border-left-color: #f28482;
}

.history-item .result {
  font-weight: bold;
  width: 80px;
}

.history-item.won .result {
  color: #2e7d32;
}

.history-item.lost .result {
  color: #c62828;
}

.history-item .delta {
  color: #555;
}

.history-item .date {
  margin-left: auto;
  color: #888;
  font-size: 0.85rem;
}

.account {
  margin-top: 24px;
}

.account-forms {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.account-forms form {
  flex: 1 1 260px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px;
  border: 1px solid #4caf50;
  border-radius: 6px;
  background: #f1f8f1;
}

.account-forms h4 {
  margin: 0 0 4px;
}

.account-forms input[type='text'] {
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: 4px;
}

.account-forms button[type='submit'] {
  margin-top: 6px;
  padding: 8px;
  background-color: #4caf50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.account-forms button[type='submit']:hover {
  background-color: #388e3c;
}

.account-message {
  color: #2e7d32;
  font-weight: bold;
}

.friends {
  flex: 1;
  text-align: left;
}

.friends h3 {
  margin-bottom: 8px;
}

.no-friends {
  color: #999;
  font-style: italic;
}

.friends-list-wrapper {
  flex: 1;
  max-height: 200px;
  overflow-y: auto;
  margin-top: 8px;
}

.friend {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.friend-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  object-fit: cover;
  border: 1px solid #ccc;
}

.friend-name {
  font-size: 1rem;
  color: #333;
}

.invite-btn {
  background-color: #4caf50;
  color: white;
  border: none;
  padding: 8px 14px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.95rem;
}

.invite-btn:hover {
  background-color: #388e3c;
}

.logout-btn {
  background-color: #dd4343;
  color: white;
  border: none;
  padding: 8px 14px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.95rem;
}
.logout-btn:hover {
  background-color: #732f26;
}
.history-wrapper {
  height: 200px;
  overflow-y: auto;
  border: 1px solid #ddd;
  border-radius: 6px;
  padding: 8px;
}

.history-list {
  list-style: none;
  margin: 0;
  padding: 0;
}

.history-item {
  background: #fafafa;
  margin-bottom: 8px;
  padding: 12px;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.loading,
.end {
  text-align: center;
  padding: 12px;
  color: #666;
}
.history-controls {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}

.history-controls button {
  padding: 6px 10px;
  background-color: #4caf50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.history-controls button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}
</style>