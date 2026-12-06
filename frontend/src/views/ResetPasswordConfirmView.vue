<template>
  <!-- CR03 krok 2: ekran otwierany z linku w e-mailu - ustawienie nowego hasła -->
  <div>
    <h2>Ustaw nowe hasło</h2>

    <div v-if="state === 'checking'" class="box"><p>Sprawdzanie linku…</p></div>

    <div v-else-if="state === 'invalid'" class="box">
      <h3>Link jest nieprawidłowy lub wygasł</h3>
      <p>Mógł już zostać użyty albo jest za stary. Poproś o nowy link do zmiany hasła.</p>
      <router-link to="/reset-password" class="main-btn">Wyślij nowy link</router-link>
    </div>

    <form v-else-if="state === 'form'" class="box" @submit.prevent="submit">
      <label>Nowe hasło:</label>
      <PasswordInput v-model="password" autocomplete="new-password" />

      <label>Powtórz nowe hasło:</label>
      <PasswordInput v-model="passwordRepeat" autocomplete="new-password" />
      <p v-if="passwordsDiffer" class="hint-error">Hasła nie są takie same.</p>

      <div v-if="error" class="error-box">{{ error }}</div>

      <button type="submit" class="main-btn" :disabled="passwordsDiffer">Zmień hasło</button>
    </form>

    <div v-else class="box">
      <h3>Hasło zostało zmienione</h3>
      <p>Możesz się teraz zalogować nowym hasłem.</p>
      <router-link to="/" class="main-btn">Przejdź do logowania</router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '@/api'
import { apiErrorMessage, rawApiError } from '@/apiErrors'
import PasswordInput from '@/components/PasswordInput.vue'

const route = useRoute()
const uid = route.query.uid || ''
const token = route.query.token || ''

const state = ref('checking') // checking | invalid | form | done
const password = ref('')
const passwordRepeat = ref('')
const error = ref('')

const passwordsDiffer = computed(() =>
  passwordRepeat.value.length > 0 && passwordRepeat.value !== password.value
)

async function submit() {
  error.value = ''
  if (password.value !== passwordRepeat.value) {
    error.value = 'Hasła nie są takie same.'
    return
  }
  try {
    await api.post('/users/password-reset/confirm/', { uid, token, new_password: password.value })
    state.value = 'done'
  } catch (err) {
    if (rawApiError(err) === 'invalid token') state.value = 'invalid'
    else error.value = apiErrorMessage(err, 'Nie udało się zmienić hasła.')
  }
}

onMounted(async () => {
  try {
    await api.post('/users/password-reset/confirm/', { uid, token })
    state.value = 'form'
  } catch {
    state.value = 'invalid'
  }
})
</script>

<style scoped>
.box {
  background-color: white;
  padding: 20px;
  margin: 30px auto;
  width: 300px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

h2 {
  text-align: center;
  margin-top: 50px;
}

h3 {
  margin-top: 0;
}

.box p {
  color: #555;
  text-align: left;
}

label {
  display: block;
  margin-top: 10px;
  margin-bottom: 5px;
  font-weight: bold;
}

.main-btn {
  display: block;
  margin-top: 15px;
  width: 100%;
  padding: 10px;
  box-sizing: border-box;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
  text-decoration: none;
}

.main-btn:hover {
  background-color: #2980b9;
}

.main-btn:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

.hint-error {
  margin: 4px 0 0;
  color: #c62828 !important;
  font-size: 0.85rem;
}

.error-box {
  margin-top: 12px;
  padding: 10px;
  background: #fdecea;
  border: 1px solid #f28482;
  border-radius: 4px;
  color: #c62828;
  font-size: 0.9rem;
  text-align: left;
}
</style>
