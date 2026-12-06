<template>
  <!-- Zaproszenia do partii od znajomych, widoczne na każdej stronie (CR22) -->
  <div v-if="invites.length" class="invite-banner">
    <div v-for="room in invites" :key="room.code" class="invite">
      <span><strong>{{ room.host }}</strong> zaprasza Cię do gry (plansza {{ room.width }}x{{ room.height }})</span>
      <button class="accept" @click="accept(room)">Zagraj</button>
      <button class="decline" @click="decline(room)">Odrzuć</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import api from '@/api'
import { joinGame } from '@/gameActions'

const invites = ref([])
const route = useRoute()
let timer = null

async function load() {
  const token = sessionStorage.getItem('token')
  if (!token || route.name === 'RoomView') return
  try {
    const { data } = await api.get('rooms/invites/', {
      headers: { Authorization: `Token ${token}` },
    })
    invites.value = data
  } catch {
    // brak połączenia - spróbujemy za chwilę
  }
}

function accept(room) {
  invites.value = []
  joinGame(room.code)
}

async function decline(room) {
  invites.value = invites.value.filter(r => r.code !== room.code)
  try {
    await api.post(`rooms/invites/${room.code}/decline/`, null, {
      headers: { Authorization: `Token ${sessionStorage.getItem('token')}` },
    })
  } catch {
    // nic - zaproszenie i tak zniknie po 30 minutach
  }
}

onMounted(() => {
  load()
  timer = setInterval(load, 8000)
})
onBeforeUnmount(() => clearInterval(timer))
</script>

<style scoped>
.invite-banner {
  background: #fff8e1;
  border-bottom: 1px solid #f2cc8f;
}

.invite {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  padding: 10px;
  color: #333;
}

.invite button {
  padding: 6px 14px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  color: #fff;
}

.accept {
  background: #4caf50;
}

.accept:hover {
  background: #388e3c;
}

.decline {
  background: #f28482;
}

.decline:hover {
  background: #e76f6f;
}
</style>
