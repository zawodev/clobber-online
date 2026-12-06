// Zapamiętywanie zalogowania (CR27).
// Reszta aplikacji czyta token i nazwę z sessionStorage, więc przy starcie
// przepisujemy je z localStorage, jeśli użytkownik zaznaczył "Zapamiętaj mnie".
const KEYS = ['token', 'username']

export function restoreRememberedLogin() {
  if (sessionStorage.getItem('token')) return
  KEYS.forEach(key => {
    const value = localStorage.getItem(key)
    if (value) sessionStorage.setItem(key, value)
  })
}

export function saveLogin(token, username, remember) {
  sessionStorage.setItem('token', token)
  sessionStorage.setItem('username', username)
  if (remember) {
    localStorage.setItem('token', token)
    localStorage.setItem('username', username)
  }
}

export function setUsername(username) {
  sessionStorage.setItem('username', username)
  if (localStorage.getItem('username')) localStorage.setItem('username', username)
}

export function clearLogin() {
  sessionStorage.clear()
  KEYS.forEach(key => localStorage.removeItem(key))
}

export function isLoggedIn() {
  return !!sessionStorage.getItem('token')
}
