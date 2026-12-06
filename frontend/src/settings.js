import { reactive, watch } from 'vue'

// Ustawienia interfejsu użytkownika (CR20) oraz wybrane warianty A/B ekranów
// (przełączniki w stopce). Wszystko zapisywane w localStorage przeglądarki.
const STORAGE_KEY = 'clobberSettings'

const defaults = {
  soundOn: true,
  animationsOn: true,
  largeUi: false,
  chatMuted: false,
  variants: {
    auth: 'A', // A: zakładki logowanie / rejestracja, B: ekran powitalny z dwoma przyciskami
    home: 'A', // A: duże kafle akcji, B: kreator krok po kroku
    game: 'A', // A: animacje i baner tury, B: statyczne podświetlenie i lista ruchów
  },
}

function load() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}')
    return {
      ...defaults,
      ...saved,
      variants: { ...defaults.variants, ...(saved.variants || {}) },
    }
  } catch {
    return { ...defaults, variants: { ...defaults.variants } }
  }
}

export const settings = reactive(load())

watch(settings, value => {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(value))
}, { deep: true })
