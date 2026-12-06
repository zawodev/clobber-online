// Backend zwraca część komunikatów po angielsku – tu tłumaczymy je na polski,
// zanim trafią do użytkownika.
const TRANSLATIONS = {
  'bad credentials': 'Nieprawidłowy login lub hasło.',
  'no such account': 'Nie ma konta o takim loginie ani adresie e-mail.',
  'wrong password': 'Nieprawidłowe hasło.',
  'username required': 'Podaj nową nazwę użytkownika.',
  'username or email already exists': 'Ta nazwa użytkownika lub adres e-mail jest już zajęty.',
  'username already taken': 'Ta nazwa użytkownika jest już zajęta.',
  'email already registered': 'Ten adres e-mail jest już zarejestrowany.',
  'invalid token': 'Nieprawidłowy lub nieaktualny link.',
  'no such user': 'Taki użytkownik nie istnieje.',
  'user does not exist': 'Taki użytkownik nie istnieje.',
  'cannot friend yourself': 'Nie możesz zaprosić do znajomych samego siebie.',
  'already friends': 'Jesteście już znajomymi.',
  'friend request already sent': 'Zaproszenie do znajomych zostało już wysłane.',
  'no such request': 'To zaproszenie już nie istnieje.',
  'invalid room code': 'Nie ma pokoju o takim kodzie.',
  'room is full': 'Ten pokój jest już pełny.',
  'already in room': 'Już jesteś w tym pokoju.',
  'not in room': 'Nie jesteś w tym pokoju.',
  'invalid challenge_id': 'Takie wyzwanie nie istnieje.',
  'Not found.': 'Nie znaleziono.',
}

// Wyciąga pierwszy komunikat z odpowiedzi DRF – może to być string, lista,
// { detail }, { error } albo { pole: [komunikaty] }.
export function rawApiError(err) {
  let data = err?.response?.data
  while (data && typeof data === 'object') {
    if (Array.isArray(data)) {
      data = data[0]
    } else {
      data = data.detail ?? data.error ?? data.non_field_errors ?? Object.values(data)[0]
    }
  }
  return typeof data === 'string' ? data : null
}

export function apiErrorMessage(err, fallback) {
  const raw = rawApiError(err)
  if (!raw) return fallback
  return TRANSLATIONS[raw] || raw
}
