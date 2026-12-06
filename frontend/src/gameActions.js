import api from '@/api'
import router from '@/router'
import { apiErrorMessage, rawApiError } from '@/apiErrors'

// Wspólne akcje "zacznij grę" używane przez oba warianty strony głównej,
// profil, listę znajomych i okno końca partii.

export const BOT_LEVELS = [
  { value: 'easy', label: 'Łatwy' },
  { value: 'medium', label: 'Średni' },
  { value: 'hard', label: 'Trudny' },
]

export const BOARD_SIZES = [
  { value: 4, label: 'Mała (4x4)' },
  { value: 6, label: 'Średnia (6x6)' },
  { value: 8, label: 'Duża (8x8)' },
]

function useToken() {
  const token = sessionStorage.getItem('token')
  if (token) api.defaults.headers.common['Authorization'] = `Token ${token}`
}

function goToRoom(code, color) {
  sessionStorage.setItem('currentRoom', code)
  router.push({ name: 'RoomView', params: { code }, query: { color } })
}

async function withAlert(fn, fallback) {
  try {
    useToken()
    return await fn()
  } catch (err) {
    console.error(err)
    alert(apiErrorMessage(err, fallback))
  }
}

export function playVsBot(level = 'easy', size = 6, height = size) {
  return withAlert(async () => {
    const { data } = await api.post('rooms/create/', {
      vs_ai: true, ai_level: level, width: size, height,
      is_public: false, creator_color: 'black',
    })
    goToRoom(data.code, data.creator_color)
  }, 'Nie udało się rozpocząć gry z komputerem.')
}

// friend = nazwa znajomego (dostanie zaproszenie) albo pusty string (gra z kodem)
export function createFriendGame(friend = '', size = 6, height = size) {
  return withAlert(async () => {
    const { data } = await api.post('rooms/create/', {
      invite: friend, width: size, height,
      is_public: false, creator_color: 'black',
    })
    goToRoom(data.code, data.creator_color)
  }, 'Nie udało się utworzyć gry.')
}

export function quickMatch() {
  return withAlert(async () => {
    const { data } = await api.post('rooms/quick-match/')
    goToRoom(data.code, data.color)
  }, 'Nie udało się znaleźć przeciwnika.')
}

export function playChallenge(challenge) {
  return withAlert(async () => {
    const { data } = await api.post('rooms/create/', {
      challenge: challenge.id, width: challenge.width, height: challenge.height,
      is_public: false, creator_color: challenge.player_color || 'black',
    })
    goToRoom(data.code, data.creator_color)
  }, 'Nie udało się rozpocząć wyzwania.')
}

export function joinGame(rawCode) {
  const code = rawCode.trim().toUpperCase()
  return withAlert(async () => {
    const { data } = await api.get(`rooms/details/${code}/`)
    const color = data.creator_color === 'white' ? 'black' : 'white'
    try {
      await api.post('rooms/join/', { code })
    } catch (err) {
      if (rawApiError(err) !== 'already in room') throw err
    }
    goToRoom(code, color)
  }, 'Nie udało się dołączyć do gry.')
}

export async function loadChallenges() {
  useToken()
  const { data } = await api.get('/challenges/')
  return [...data].sort((a, b) => a.id - b.id)
}

// Wyzwanie dnia (CR25): codziennie inne wyzwanie z listy, takie samo dla wszystkich.
export function dailyChallenge(challenges) {
  if (!challenges.length) return null
  const day = Math.floor(Date.now() / 86400000)
  return challenges[day % challenges.length]
}

export async function loadFriends() {
  useToken()
  const username = sessionStorage.getItem('username')
  const { data } = await api.get(`/users/profile/${username}/`)
  return data.friends
}
