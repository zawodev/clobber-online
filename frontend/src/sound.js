import { settings } from '@/settings'

// Krótkie, ciche dźwięki bez plików audio (CR20: można je wyłączyć w ustawieniach).
let ctx = null

function tone(freq, duration = 0.12, delay = 0) {
  if (!settings.soundOn) return
  try {
    ctx = ctx || new (window.AudioContext || window.webkitAudioContext)()
    const osc = ctx.createOscillator()
    const gain = ctx.createGain()
    const start = ctx.currentTime + delay
    osc.frequency.value = freq
    gain.gain.setValueAtTime(0.08, start)
    gain.gain.exponentialRampToValueAtTime(0.001, start + duration)
    osc.connect(gain).connect(ctx.destination)
    osc.start(start)
    osc.stop(start + duration)
  } catch {
    // brak obsługi dźwięku w przeglądarce - po prostu nic nie gramy
  }
}

export const sounds = {
  move: () => tone(520),
  invalid: () => tone(180, 0.15),
  win: () => { tone(523, 0.15); tone(659, 0.15, 0.15); tone(784, 0.25, 0.3) },
  lose: () => { tone(392, 0.2); tone(311, 0.3, 0.2) },
}
