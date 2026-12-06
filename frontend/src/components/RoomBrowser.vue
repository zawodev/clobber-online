<template>
  <div class="rooms-view">
    <p class="room-explain">
      <strong>Pokój</strong> to osobny stół do gry. Tworzysz go, a drugi gracz dołącza do niego
      z listy poniżej albo wpisując jego kod.
    </p>
    <div class="join-by-code">
      <input
        v-model="codeInput"
        type="text"
        placeholder="Wpisz kod pokoju…"
        @keyup.enter="joinByCode"
      />
      <!-- CR15: nieaktywny przy pustym kodzie -->
      <button @click="joinByCode" class="join-btn" :disabled="!codeInput.trim()">
        Dołącz
      </button>
    </div>

    <!-- Create Room Panel -->
    <div class="create-panel">
      <h3>Utwórz pokój</h3>
      <div class="field">
        <label>Szerokość: {{ form.width }}
          <HelpTip text="Liczba pól w poziomie. Mniejsza plansza to krótsza partia." />
        </label>
        <input type="range" min="1" max="10" v-model.number="form.width" />
      </div>
      <div class="field">
        <label>Wysokość: {{ form.height }}
          <HelpTip text="Liczba pól w pionie. Mniejsza plansza to krótsza partia." />
        </label>
        <input type="range" min="1" max="10" v-model.number="form.height" />
      </div>
      <div class="field">
        <label>
          <input type="checkbox" v-model="form.is_public" />
          Publiczny
          <HelpTip text="Pokój publiczny widać na liście poniżej i każdy może dołączyć. Niepubliczny: dołączyć można tylko znając kod." />
        </label>
      </div>
      <div class="field">
        <label>Twój kolor:</label>
        <select v-model="form.creator_color">
          <option value="black">Czarne</option>
          <option value="white">Białe</option>
        </select>
        <HelpTip text="Czarne zawsze zaczynają partię." />
      </div>
      <button @click="createRoom" class="create-btn">
        Utwórz
      </button>
    </div>

    <h2>Publiczne pokoje</h2>
    <button @click="loadRooms" class="join-btn">
      Odśwież listę
    </button>

    <div v-if="loading" class="loading">Ładowanie…</div>

    <div v-else>
      <div v-if="rooms.length === 0" class="no-rooms">
        Brak publicznych pokoi
      </div>

      <div v-else class="rooms-list">
        <div
          v-for="room in rooms"
          :key="room.code"
          class="room-item"
        >
          <div class="info">
            <p><strong>Kod:</strong> {{ room.code }}</p>
            <p><strong>Gospodarz:</strong> {{ room.host }}</p>
            <p><strong>Gracze:</strong> {{ room.players.length }}</p>
            <p><strong>Rozmiar planszy:</strong> {{ room.width }}×{{ room.height }}</p>
            <p><strong>Utworzono:</strong> {{ formatDate(room.created_at) }}</p>
          </div>
          <button @click="joinRoom(room.code, room.creator_color)" class="join-btn">
            Dołącz
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import api from '@/api';
import { apiErrorMessage, rawApiError } from '@/apiErrors';
import { useRouter } from 'vue-router';
import HelpTip from '@/components/HelpTip.vue';

const rooms       = ref([]);
const loading     = ref(true);
const router = useRouter();
const codeInput = ref('');

// Form state for creation
const form = ref({
  is_public: true,
  width: 6,
  height: 6,
  creator_color: 'black'
});


const token = sessionStorage.getItem('token');
if (token) {
  api.defaults.headers.common['Authorization'] = `Token ${token}`;
}

async function loadRooms() {
  loading.value = true;
  try {
    const { data } = await api.get('rooms/public/');
    rooms.value = data;
  } catch (err) {
    console.error('Nie udało się pobrać listy pokoi', err);
    alert('Błąd ładowania pokoi.');
  } finally {
    loading.value = false;
  }
}

// Join a room by code
async function joinRoom(code, creator_color) {
  try {
    await api.post('rooms/join/', { code });
    sessionStorage.setItem('currentRoom', code);
    const colorr = creator_color == "white" ? "black" : "white";
    router.push({ name: 'RoomView', params: { code },query: { color: colorr } });
  } catch (err) {
    if (rawApiError(err) === 'already in room') {
      sessionStorage.setItem('currentRoom', code);
      const colorr = creator_color == "white" ? "black" : "white";
      router.push({
        name: 'RoomView',
        params: { code },
        query: { color: colorr }
      });
      return;
    }

    console.error('Błąd dołączania do pokoju', err);
    alert(apiErrorMessage(err, 'Nie udało się dołączyć do pokoju.'));
  }
}

async function createRoom() {
  try {
    const payload = { ...form.value };
    const { data } = await api.post('rooms/create/', payload);

    // Save to localStorage array "createdRooms"
    const existing = JSON.parse(localStorage.getItem('createdRooms') || '[]');
    existing.push(data.code);
    localStorage.setItem('createdRooms', JSON.stringify(existing));
    sessionStorage.setItem('currentRoom', data.code);
      const code = data.code;
    const colorr = data.creator_color
      router.push({ name: 'RoomView', params: { code },query: { color: colorr } });
  } catch (err) {
    console.error('Błąd tworzenia pokoju', err);
    alert(apiErrorMessage(err, 'Nie udało się utworzyć pokoju.'));
  }
}
async function joinByCode() {
  const code = codeInput.value.trim();
  if (!code) return;
  try {
    const { data } = await api.get(`rooms/details/${code}/`);
    joinRoom(code, data.creator_color);
  } catch (err) {
    alert(err.response?.status === 404
      ? 'Nie ma pokoju o takim kodzie.'
      : apiErrorMessage(err, 'Nie udało się dołączyć do pokoju.'));
  }
}

// Utility: format ISO timestamp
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

onMounted(loadRooms);
</script>

<style scoped>
.rooms-view {
  max-width: 700px;
  margin: 0 auto;
  padding: 16px;
}

.room-explain {
  color: #555;
  text-align: left;
}

.join-by-code {
  display: flex;
  justify-content: center;
  gap: 8px;
  margin-bottom: 16px;
}

.join-by-code input {
  padding: 8px;
  border: 1px solid #ccc;
  border-radius: 6px;
}

.join-btn:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.create-panel {
  border: 1px solid #4caf50;
  padding: 12px;
  border-radius: 6px;
  margin-bottom: 20px;
  background: #f1f8f1;
}
.create-panel h3 {
  margin-top: 0;
}
.field {
  margin: 8px 0;
}
.create-btn {
  background-color: #197b30;
  color: white;
  border: none;
  padding: 8px 14px;
  border-radius: 6px;
  cursor: pointer;
}
.create-btn:hover {
  background-color: #145c24;
}

.loading,
.no-rooms {
  text-align: center;
  color: #666;
  font-style: italic;
  margin-top: 24px;
}

.rooms-list {
  max-height: 450px;
  overflow-y: auto;
  margin-top: 16px;
  border: 1px solid #ddd;
  border-radius: 6px;
}

.room-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  border-bottom: 1px solid #eee;
}

.room-item:last-child {
  border-bottom: none;
}

.info p {
  margin: 4px 0;
}

.join-btn {
  background-color: #4caf50;
  color: white;
  border: none;
  padding: 8px 14px;
  border-radius: 6px;
  cursor: pointer;
}

.join-btn:hover {
  background-color: #388e3c;
}
</style>