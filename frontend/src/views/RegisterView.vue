<template>
  <div>
    <AuthTabs v-if="variant === 'A'" active="register" />
    <h2 v-else>Zakładanie konta</h2>

    <form :class="{ 'with-tabs': variant === 'A' }" @submit.prevent="submitRegister">
      <label>Login:</label>
      <input v-model="userForm.username" type="text" autocomplete="username" required />

      <label>Email:</label>
      <input v-model="userForm.email" type="email" autocomplete="email" required />

      <label>Hasło:</label>
      <PasswordInput v-model="userForm.password" autocomplete="new-password" />

      <!-- CR01: powtórzenie hasła -->
      <label>Powtórz hasło:</label>
      <PasswordInput v-model="passwordRepeat" autocomplete="new-password" />
      <p v-if="passwordsDiffer" class="hint-error">Hasła nie są takie same.</p>

      <div v-if="error" class="error-box">{{ error }}</div>

      <button type="submit" :disabled="passwordsDiffer">Zarejestruj się</button>
    </form>
    <p v-if="variant === 'B'">
      <router-link to="/">Wróć</router-link>
      &nbsp;|&nbsp; Masz już konto? <router-link to="/">Zaloguj się</router-link>
    </p>
  </div>
</template>

<script>
import api from "@/api"
import { apiErrorMessage } from "@/apiErrors"
import { settings } from '@/settings'
import AuthTabs from '@/components/AuthTabs.vue'
import PasswordInput from '@/components/PasswordInput.vue'

export default {
  components: { AuthTabs, PasswordInput },
  data() {
    return {
      userForm: {
        username: '',
        email: '',
        password: ''
      },
      passwordRepeat: '',
      error: '',
    }
  },
  computed: {
    variant() {
      return settings.variants.auth
    },
    passwordsDiffer() {
      return this.passwordRepeat.length > 0 && this.passwordRepeat !== this.userForm.password
    }
  },
  methods: {
    submitRegister() {
      this.error = ''
      if (this.userForm.password !== this.passwordRepeat) {
        this.error = 'Hasła nie są takie same.'
        return
      }
      api.post("/users/register/", this.userForm)
        .then(response => {
          const data = response.data;

          sessionStorage.setItem("username", data.username);

          alert("Rejestracja zakończona pomyślnie!");
          this.$router.push("/tutorial");

        })
        .catch(error => {
          if (error.response && error.response.status === 400) {
            this.error = apiErrorMessage(error, "Nieprawidłowe dane rejestracyjne.");
          } else {
            this.error = "Błąd połączenia z serwerem.";
            console.error(error);
          }
        });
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

button:disabled {
  background-color: #ccc;
  cursor: not-allowed;
}

p {
  text-align: center;
  margin-top: 15px;
}

.hint-error {
  margin: 4px 0 0;
  color: #c62828;
  font-size: 0.85rem;
  text-align: left;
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

a {
  color: #3498db;
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}
</style>
