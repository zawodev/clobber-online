<template>
  <!-- CR03 krok 1: prośba o link do zmiany hasła (link przychodzi e-mailem) -->
  <div>
    <h2>Nie pamiętasz hasła?</h2>

    <form v-if="!sent" @submit.prevent="submit">
      <p class="info">Podaj swój login albo e-mail. Wyślemy Ci link do ustawienia nowego hasła.</p>

      <label>Login lub e-mail:</label>
      <input v-model="login" type="text" autocomplete="username" required />

      <div v-if="error" class="error-box">{{ error }}</div>

      <button type="submit" :disabled="sending">{{ sending ? 'Wysyłanie…' : 'Wyślij link' }}</button>
    </form>

    <div v-else class="success-box">
      <h3>Sprawdź skrzynkę e-mail</h3>
      <p>
        Jeśli konto <strong>{{ login }}</strong> istnieje, wysłaliśmy na przypisany do niego adres e-mail
        wiadomość z linkiem do zmiany hasła.
      </p>
      <p class="small">Nie widzisz wiadomości? Sprawdź folder ze spamem albo wyślij ją ponownie.</p>
      <button type="button" class="secondary" @click="submit">Wyślij ponownie</button>
      <router-link to="/" class="back-btn">Wróć do logowania</router-link>
    </div>

    <p v-if="!sent"><router-link to="/">Wróć do logowania</router-link></p>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '@/api'
import { apiErrorMessage } from '@/apiErrors'

const login = ref('')
const error = ref('')
const sent = ref(false)
const sending = ref(false)

async function submit() {
  error.value = ''
  sending.value = true
  try {
    await api.post('/users/password-reset/', { login: login.value })
    sent.value = true
  } catch (err) {
    error.value = apiErrorMessage(err, 'Nie udało się wysłać wiadomości. Spróbuj ponownie.')
  } finally {
    sending.value = false
  }
}
</script>

<style scoped>
form,
.success-box {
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

.info,
.success-box p {
  margin-top: 0;
  color: #555;
  text-align: left;
}

.small {
  font-size: 0.85rem;
}

label {
  display: block;
  margin-top: 10px;
  margin-bottom: 5px;
  font-weight: bold;
}

input {
  width: 100%;
  padding: 8px;
  box-sizing: border-box;
  border-radius: 4px;
  border: 1px solid #ccc;
}

button,
.back-btn {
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

button:hover,
.back-btn:hover {
  background-color: #2980b9;
}

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

button.secondary {
  background: #fff;
  color: #3498db;
  border: 1px solid #3498db;
}

button.secondary:hover {
  background: #eaf4fb;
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

p {
  text-align: center;
}

a {
  color: #3498db;
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}
</style>
