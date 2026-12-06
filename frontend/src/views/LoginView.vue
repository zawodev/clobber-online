<template>
  <div>
    <!-- Wariant B: ekran powitalny z dwoma równorzędnymi przyciskami (CR04) -->
    <div v-if="variant === 'B' && !showForm" class="welcome">
      <img class="welcome-logo" src="@/assets/logo.png" alt="Clobber Online" />
      <h2>Witaj w Clobber Online</h2>
      <p class="welcome-text">Spokojna, logiczna gra planszowa dla dwóch osób.</p>
      <div class="welcome-buttons">
        <button class="big-btn primary" @click="showForm = true">Mam już konto</button>
        <router-link to="/register" class="big-btn secondary">Jestem tu pierwszy raz</router-link>
      </div>
    </div>

    <template v-else>
      <!-- Wariant A: zakładki "Zaloguj się / Załóż konto" -->
      <AuthTabs v-if="variant === 'A'" active="login" />
      <h2 v-else>Logowanie</h2>

      <form :class="{ 'with-tabs': variant === 'A' }" @submit.prevent="submitLogin">
        <label>Login lub e-mail:</label>
        <input v-model="LoginInfo.username" type="text" autocomplete="username" required />

        <label>Hasło:</label>
        <PasswordInput v-model="LoginInfo.password" />

        <label class="remember">
          <input v-model="remember" type="checkbox" />
          Zapamiętaj mnie na tym urządzeniu
        </label>

        <!-- CR05: konkretny komunikat zamiast okienka "Złe dane logowania" -->
        <div v-if="error" class="error-box">
          <template v-if="error === 'no such account'">
            Nie ma konta o takim loginie. Sprawdź pisownię albo
            <router-link to="/register">załóż nowe konto</router-link>.
          </template>
          <template v-else-if="error === 'wrong password'">
            Nieprawidłowe hasło.
            <router-link to="/reset-password">Nie pamiętasz hasła?</router-link>
          </template>
          <template v-else>{{ error }}</template>
        </div>

        <button type="submit">Zaloguj</button>
        <p class="forgot"><router-link to="/reset-password">Nie pamiętasz hasła?</router-link></p>
        <p>Lub zaloguj się przez <button type="button" class="google-button" @click="redirectToGoogleSSO"><img
              src="@/assets/goggle.png" alt="" /> Google</button></p>
      </form>

      <p v-if="variant === 'B'">
        <a href="#" @click.prevent="showForm = false">Wróć</a>
        &nbsp;|&nbsp; Nie masz konta? <router-link to="/register">Załóż konto</router-link>
      </p>
    </template>
  </div>
</template>

<script>
import api from '@/api'
import { rawApiError } from '@/apiErrors'
import { saveLogin } from '@/auth'
import { settings } from '@/settings'
import AuthTabs from '@/components/AuthTabs.vue'
import PasswordInput from '@/components/PasswordInput.vue'

export default {
  components: { AuthTabs, PasswordInput },
  data() {
    return {
      LoginInfo: {
        username: '',
        password: ''
      },
      remember: true,
      error: '',
      showForm: false,
    }
  },
  computed: {
    variant() {
      return settings.variants.auth
    }
  },
  methods: {
    submitLogin() {
      this.error = ''
      api.post("/users/login/", this.LoginInfo)
        .then(response => {
          const data = response.data;
          saveLogin(data.token, data.username || this.LoginInfo.username, this.remember);
          this.$router.push('/home');
        })
        .catch(error => {
          this.error = error.response ? (rawApiError(error) || 'Nie udało się zalogować.') : 'Błąd połączenia z serwerem.'
        })
    },
    redirectToGoogleSSO() {
      window.location.href = process.env.VUE_APP_SSOLINK;
    }
  }
}
</script>

<style scoped>
form {
  background-color: white;
  padding: 20px;
  margin: 50px auto;
  width: 300px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

form.with-tabs {
  margin-top: 0;
  border-radius: 0 0 8px 8px;
}

h2 {
  text-align: center;
  margin-bottom: 20px;
}

label {
  display: block;
  margin-top: 10px;
  margin-bottom: 5px;
  font-weight: bold;
}

label.remember {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: normal;
}

label.remember input {
  width: auto;
}

input {
  width: 100%;
  padding: 8px;
  box-sizing: border-box;
  border-radius: 4px;
  border: 1px solid #ccc;
}

button {
  margin-top: 15px;
  width: 100%;
  padding: 10px;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: bold;
}


button:hover {
  background-color: #2980b9;
}

p {
  text-align: center;
  margin-top: 15px;
}

p.forgot {
  margin: 8px 0 0;
  font-size: 0.9rem;
}

a {
  color: #3498db;
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}

button img {
  height: 1.2em;
  width: auto;
  object-fit: contain;
}

.google-button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background-color: #fff;
  color: #444;
  border: 1px solid #ccc;
}

.google-button:hover {
  background-color: #f5f5f5;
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

.welcome {
  max-width: 420px;
  margin: 60px auto;
  padding: 30px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.welcome-logo {
  max-height: 70px;
}

.welcome-text {
  color: #555;
}

.welcome-buttons {
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin-top: 24px;
}

.big-btn {
  display: block;
  margin: 0;
  padding: 18px;
  font-size: 1.15rem;
  font-weight: bold;
  border-radius: 8px;
  text-decoration: none;
  cursor: pointer;
}

.big-btn.primary {
  background: #3498db;
  color: #fff;
  border: 2px solid #3498db;
}

.big-btn.secondary {
  background: #fff;
  color: #3498db;
  border: 2px solid #3498db;
}

.big-btn.secondary:hover {
  background: #eaf4fb;
  text-decoration: none;
}
</style>
