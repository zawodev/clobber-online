<template>
  <div class="friends-view">
    <h2>Znajdź gracza</h2>
    <form class="search" @submit.prevent="searchPlayer">
      <input v-model="search" type="text" placeholder="Wpisz nazwę gracza lub jej fragment…" @input="onSearchInput" />
      <button type="submit" :disabled="!search.trim()">Szukaj</button>
    </form>
    <!-- podpowiedzi: fragment nazwy i literówki też coś znajdą -->
    <div v-if="search.trim() && searched" class="suggestions">
      <p v-if="!suggestions.length" class="no-requests">Nie znaleziono gracza podobnego do „{{ search.trim() }}”.</p>
      <template v-else>
        <p v-if="!exactMatch" class="hint">Czy chodziło Ci o:</p>
        <router-link v-for="u in suggestions" :key="u.username" :to="`/profile/${u.username}`" class="suggestion">
          <img :src="u.avatar || require('@/assets/def_profile.png')" class="sugg-avatar" />
          <strong>{{ u.username }}</strong>
          <small>ELO {{ u.elo }}</small>
        </router-link>
      </template>
    </div>

    <!-- CR22: zaproszenie znajomego do partii -->
    <h2>Twoi znajomi</h2>
    <div v-if="!friends.length" class="no-requests">
      Nie masz jeszcze znajomych. Wyszukaj gracza powyżej i zaproś go z jego profilu.
    </div>
    <div v-else class="requests-list">
      <div v-for="f in friends" :key="f.username" class="request-item">
        <div class="info">
          <router-link :to="`/profile/${f.username}`"><strong>{{ f.username }}</strong></router-link>
          <small>Ranking ELO: {{ f.elo }}</small>
        </div>
        <div class="actions">
          <button class="play" @click="createFriendGame(f.username)">Zaproś do gry</button>
        </div>
      </div>
    </div>

    <h2>Zaproszenia do znajomych</h2>

    <div v-if="loading" class="loading">
      Ładowanie…
    </div>

    <div v-else>
      <div v-if="requests.length === 0" class="no-requests">
        Brak oczekujących zaproszeń
      </div>

      <div v-else class="requests-list">
        <div
          v-for="req in requests"
          :key="req.id"
          class="request-item"
        >
          <div class="info">
            <strong>{{ req.from_username }}</strong>
            <small>{{ formatDate(req.created) }}</small>
          </div>
          <div class="actions">
            <button @click="respond(req.id, 'accept')">Akceptuj</button>
            <button @click="respond(req.id, 'decline')">Odrzuć</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '@/api';
import { createFriendGame, loadFriends } from '@/gameActions';

const requests = ref([]);
const loading  = ref(true);
const friends = ref([]);
const search = ref('');
const router = useRouter();

const suggestions = ref([]);
const searched = ref(false);
let searchTimer = null;

const exactMatch = computed(() =>
  suggestions.value.find(u => u.username.toLowerCase() === search.value.trim().toLowerCase())
);

async function loadSuggestions() {
  const q = search.value.trim();
  if (!q) {
    suggestions.value = [];
    searched.value = false;
    return;
  }
  try {
    const { data } = await api.get('users/search/', { params: { q } });
    if (q === search.value.trim()) {
      suggestions.value = data;
      searched.value = true;
    }
  } catch (err) {
    console.error('Wyszukiwanie graczy nie powiodło się', err);
  }
}

// podpowiedzi w trakcie pisania (z krótkim opóźnieniem)
function onSearchInput() {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(loadSuggestions, 250);
}

async function searchPlayer() {
  clearTimeout(searchTimer);
  await loadSuggestions();
  // dokładne trafienie albo jedyna podpowiedź -> od razu profil
  const target = exactMatch.value || (suggestions.value.length === 1 ? suggestions.value[0] : null);
  if (target) router.push(`/profile/${target.username}`);
}

async function refreshFriends() {
  try {
    friends.value = await loadFriends();
  } catch { /* brak znajomych */ }
}

// ensure auth header
const token = sessionStorage.getItem('token');
if (token) {
  api.defaults.headers.common['Authorization'] = `Token ${token}`;
}

// fetch incoming requests
async function loadRequests() {
  loading.value = true;
  try {
    const { data } = await api.get('users/friend-request/incoming/');
    requests.value = data;
  } catch (err) {
    console.error('Failed to load friend requests', err);
    alert('Nie udało się pobrać zaproszeń.');
  } finally {
    loading.value = false;
  }
}

// respond to a request
async function respond(id, action) {
  try {
    await api.post(`users/friend-request/${id}/respond/`, { action });
    // remove from list
    requests.value = requests.value.filter(r => r.id !== id);
    if (action === 'accept') refreshFriends();
  } catch (err) {
    console.error('Failed to respond to friend request', err);
    alert('Coś poszło nie tak przy wysyłaniu odpowiedzi.');
  }
}

// utility to format ISO timestamp
function formatDate(iso) {
  const d = new Date(iso);
  return d.toLocaleString('pl-PL', {
    year:   'numeric',
    month:  '2-digit',
    day:    '2-digit',
    hour:   '2-digit',
    minute: '2-digit',
  });
}

onMounted(() => {
  loadRequests();
  refreshFriends();
});
</script>

<style scoped>
.friends-view {
  max-width: 600px;
  margin: 0 auto;
  padding: 16px;
}

.search {
  display: flex;
  justify-content: center;
  gap: 8px;
}

.search input {
  flex: 1;
  max-width: 320px;
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: 6px;
}

.search button {
  padding: 8px 14px;
  background-color: #4caf50;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.search button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.info a {
  text-decoration: none;
}

.loading,
.no-requests {
  text-align: center;
  color: #666;
  font-style: italic;
  margin-top: 24px;
}

.requests-list {
  max-height: 400px;       /* scroll if too many */
  overflow-y: auto;
  margin-top: 16px;
  border: 1px solid #ddd;
  border-radius: 6px;
}

.request-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  border-bottom: 1px solid #eee;
}

.request-item:last-child {
  border-bottom: none;
}

.info {
  display: flex;
  flex-direction: column;
}

.info strong {
  color: #2e7d32;
}

.info small {
  color: #999;
  font-size: 0.85em;
}

.actions button {
  margin-left: 8px;
  padding: 6px 10px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.actions button:first-child {
  background-color: #4caf50;
  color: white;
}

.actions button:first-child:hover {
  background-color: #388e3c;
}

.actions button:last-child {
  background-color: #f44336;
  color: white;
}

.actions button:last-child:hover {
  background-color: #c62828;
}

.actions button.play {
  background-color: #4caf50;
  color: white;
}

.actions button.play:hover {
  background-color: #388e3c;
}

.suggestions {
  max-width: 420px;
  margin: 10px auto 0;
  text-align: left;
}

.suggestions .hint {
  margin: 0 0 6px;
  color: #666;
}

.suggestion {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border: 1px solid #ddd;
  border-top: none;
  color: #2e7d32;
  text-decoration: none;
}

.suggestion:first-of-type {
  border-top: 1px solid #ddd;
  border-radius: 6px 6px 0 0;
}

.suggestion:last-child {
  border-radius: 0 0 6px 6px;
}

.suggestion:hover {
  background: #f1f8f1;
}

.suggestion small {
  margin-left: auto;
  color: #888;
}

.sugg-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  object-fit: cover;
  border: 1px solid #ccc;
}
</style>