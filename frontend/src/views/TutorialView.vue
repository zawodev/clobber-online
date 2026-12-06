<template>
  <div class="tutorial">
    <h2>Jak grać w Clobber</h2>
    <p class="step-count">
      Krok {{ stepIndex + 1 }} z {{ steps.length }}
      | <a href="#" class="skip-link" @click.prevent="finish">Pomiń samouczek</a>
    </p>

    <div class="tutorial-panel">
      <div class="lesson">
        <h3>{{ step.title }}</h3>
        <p v-for="(paragraph, i) in step.text" :key="i">{{ paragraph }}</p>
      </div>

      <div class="practice">
        <div
          class="board"
          :style="{ gridTemplateColumns: `repeat(${cols}, ${TILE}px)` }"
        >
          <div
            v-for="(cell, idx) in boardFlat"
            :key="idx"
            class="cell"
            :class="{
              'cell--light': isLight(idx),
              'cell--dark': !isLight(idx),
              'cell--selected': selectedIdx === idx,
              'cell--legal': legalTargets.includes(idx),
              'cell--last': lastMove.includes(idx)
            }"
            :style="{ width: `${TILE}px`, height: `${TILE}px` }"
            @click="onCellClick(idx)"
          >
            <div v-if="cell" class="piece" :class="cell === 'w' ? 'black' : 'white'"></div>
          </div>
        </div>

        <div v-if="step.opponent" class="turn">
          <span>Ruch:</span>
          <span class="current-player-circle" :class="turn === 'w' ? 'black' : 'white'"></span>
        </div>

        <p class="status" :class="`status--${status.kind}`">{{ status.text }}</p>

        <button class="reset-btn" @click="resetBoard">Od nowa</button>
      </div>
    </div>

    <div class="step-buttons">
      <button class="back-btn" :disabled="stepIndex === 0" @click="goToStep(stepIndex - 1)">
        Wstecz
      </button>
      <button
        v-if="!isLastStep"
        class="next-btn"
        :disabled="!stepDone"
        @click="goToStep(stepIndex + 1)"
      >
        Dalej
      </button>
      <button v-else class="next-btn" :disabled="!stepDone" @click="finish">
        {{ isLoggedIn ? 'Przejdź do gry' : 'Zaloguj się i zagraj' }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'

const TILE = 60
const OPPONENT_DELAY = 700
const DIRECTIONS = [[-1, 0], [1, 0], [0, -1], [0, 1]]

// Plansze zapisane jako wiersze: W – bierka gracza, B – bierka komputera, . – puste pole.
// Gracz ma czarne (tak jak w wyzwaniach i grze z komputerem), komputer białe.
const steps = [
  {
    title: 'Zbijanie',
    text: [
      'Clobber to gra dla dwóch osób na planszy w kratkę. Ty grasz czarnymi, przeciwnik białymi.',
      'Każdy ruch to zbicie. Przesuwasz swoją bierkę na sąsiednie pole, na którym stoi bierka przeciwnika – tamta znika z planszy, a Twoja zajmuje jej miejsce.'
    ],
    prompt: 'Kliknij czarną bierkę, a potem białą obok niej.',
    done: 'Gotowe – czarna bierka zajęła miejsce białej.',
    board: ['WB'],
    opponent: false
  },
  {
    title: 'Cztery kierunki',
    text: [
      'Bić można w górę, w dół, w lewo i w prawo, zawsze tylko o jedno pole.',
      'Gdy zaznaczysz bierkę, wszystkie białe, które możesz nią zbić, dostaną czerwoną ramkę.'
    ],
    prompt: 'Zaznacz czarną bierkę na środku – zobaczysz cztery możliwe zbicia. Wybierz dowolne.',
    done: 'Dobrze. Każda z czterech białych bierek była do zbicia.',
    board: ['.B.', 'BWB', '.B.'],
    opponent: false
  },
  {
    title: 'Czego nie wolno',
    text: [
      'Nie można bić po skosie, wchodzić na puste pole ani zbijać własnych bierek. Zostaje tylko biała bierka stojąca tuż obok – nad, pod albo z boku.',
      'Na tej planszy czarne mają jedno dozwolone zbicie. Poklikaj też w inne pola i zobacz, co się stanie.'
    ],
    prompt: 'Znajdź jedyne dozwolone zbicie.',
    done: 'Zgadza się – to był jedyny możliwy ruch.',
    board: ['B..', '.WW', '.B.'],
    opponent: false
  },
  {
    title: 'Ostatni ruch wygrywa',
    text: [
      'Gracze ruszają się na zmianę i nie można pasować. Kto w swojej kolejce nie ma żadnego zbicia, przegrywa – więc wygrywa ten, kto zbije jako ostatni.',
      'Teraz na Twoje ruchy odpowiada komputer. Jeden z trzech możliwych ruchów czarnych prowadzi do przegranej – znajdź taki, po którym to białe zostaną bez ruchu.'
    ],
    prompt: 'Twój ruch. Zastanów się, co mogą odpowiedzieć białe.',
    win: 'Białe nie mają już ruchu – wygrana!',
    lose: 'Białe wykonały ostatnie zbicie i czarne zostały bez ruchu. Kliknij „Od nowa” i spróbuj inaczej.',
    board: ['WBWB'],
    opponent: true,
    mustWin: true
  },
  {
    title: 'Cała partia',
    text: [
      'Na koniec zagraj krótką partię z komputerem na planszy 3×3.',
      'W trakcie gry robi się coraz więcej pustych pól. Bierka, która nie ma już żadnego sąsiada, nie może się ruszyć, a plansza rozpada się na osobne grupy, które na siebie nie wpływają. Liczy się, kto ma w nich w sumie więcej ruchów w zapasie.'
    ],
    prompt: 'Zaczynasz. Zagraj do końca partii.',
    win: 'Wygrana! Znasz już wszystkie zasady.',
    lose: 'Tym razem wygrały białe. Zagraj jeszcze raz albo zakończ samouczek.',
    board: ['WBW', 'BWB', 'WBW'],
    opponent: true,
    mustWin: false
  }
]

const router = useRouter()

const stepIndex = ref(0)
const board = ref([])
const selected = ref(null) // { r, c }
const turn = ref('w')
const result = ref(null) // null | 'done' | 'win' | 'lose'
const feedback = ref('')
const lastMove = ref([])
const completed = ref([])
let opponentTimer = null

const step = computed(() => steps[stepIndex.value])
const isLastStep = computed(() => stepIndex.value === steps.length - 1)
const stepDone = computed(() => completed.value.includes(stepIndex.value))
const isLoggedIn = !!sessionStorage.getItem('token')

const cols = computed(() => board.value[0]?.length || 0)
const boardFlat = computed(() => board.value.flat())
const selectedIdx = computed(() =>
  selected.value ? toIndex(selected.value.r, selected.value.c) : null
)
const legalTargets = computed(() => {
  if (!selected.value) return []
  return targetsFrom(board.value, selected.value.r, selected.value.c)
    .map(([r, c]) => toIndex(r, c))
})

const status = computed(() => {
  if (feedback.value) return { kind: 'error', text: feedback.value }
  if (result.value === 'done') return { kind: 'success', text: step.value.done }
  if (result.value === 'win') return { kind: 'success', text: step.value.win }
  if (result.value === 'lose') {
    return { kind: step.value.mustWin ? 'error' : 'info', text: step.value.lose }
  }
  if (turn.value === 'b') return { kind: 'info', text: 'Białe wykonują ruch…' }
  if (selected.value) {
    return { kind: 'info', text: 'Kliknij białą bierkę z czerwoną ramką, żeby ją zbić.' }
  }
  return { kind: 'info', text: step.value.prompt }
})

function parseBoard(rows) {
  return rows.map(row =>
    row.split('').map(ch => (ch === 'W' ? 'w' : ch === 'B' ? 'b' : null))
  )
}

function toIndex(r, c) {
  return r * cols.value + c
}

function isLight(idx) {
  const r = Math.floor(idx / cols.value)
  const c = idx % cols.value
  return (r + c) % 2 === 0
}

function opposite(color) {
  return color === 'w' ? 'b' : 'w'
}

function targetsFrom(b, r, c) {
  const color = b[r][c]
  if (!color) return []
  return DIRECTIONS
    .map(([dr, dc]) => [r + dr, c + dc])
    .filter(([nr, nc]) => b[nr]?.[nc] === opposite(color))
}

function allMoves(b, color) {
  const moves = []
  b.forEach((row, r) => {
    row.forEach((cell, c) => {
      if (cell !== color) return
      targetsFrom(b, r, c).forEach(to => moves.push({ from: [r, c], to }))
    })
  })
  return moves
}

function applyMove(b, { from, to }) {
  b[to[0]][to[1]] = b[from[0]][from[1]]
  b[from[0]][from[1]] = null
}

function markDone() {
  if (!completed.value.includes(stepIndex.value)) {
    completed.value.push(stepIndex.value)
  }
}

function onCellClick(idx) {
  if (result.value || turn.value !== 'w') return

  const r = Math.floor(idx / cols.value)
  const c = idx % cols.value
  const cell = board.value[r][c]
  const sel = selected.value

  if (sel && sel.r === r && sel.c === c) {
    selected.value = null
    feedback.value = ''
    return
  }

  if (sel && legalTargets.value.includes(idx)) {
    playerMove({ from: [sel.r, sel.c], to: [r, c] })
    return
  }

  const isNeighbour = sel && Math.abs(sel.r - r) + Math.abs(sel.c - c) === 1

  if (cell === 'w') {
    if (isNeighbour) {
      feedback.value = 'Własnych bierek nie zbijasz.'
      return
    }
    if (targetsFrom(board.value, r, c).length === 0) {
      selected.value = null
      feedback.value = 'Ta bierka nie ma obok siebie żadnej białej, więc nie może się ruszyć.'
      return
    }
    selected.value = { r, c }
    feedback.value = ''
    return
  }

  if (!sel) {
    feedback.value = 'Najpierw zaznacz jedną z czarnych bierek.'
    return
  }

  if (cell === null) {
    feedback.value = 'Na puste pole nie można przejść – każdy ruch musi być zbiciem.'
  } else if (Math.abs(sel.r - r) === 1 && Math.abs(sel.c - c) === 1) {
    feedback.value = 'Po skosie nie wolno bić.'
  } else {
    feedback.value = 'Ta bierka stoi za daleko – bić można tylko na sąsiednie pole.'
  }
}

function playerMove(move) {
  applyMove(board.value, move)
  lastMove.value = [toIndex(...move.from), toIndex(...move.to)]
  selected.value = null
  feedback.value = ''

  if (!step.value.opponent) {
    result.value = 'done'
    markDone()
    return
  }

  if (allMoves(board.value, 'b').length === 0) {
    result.value = 'win'
    markDone()
    return
  }

  turn.value = 'b'
  opponentTimer = setTimeout(opponentMove, OPPONENT_DELAY)
}

// Komputer wybiera ruch, po którym czarne mają najmniej odpowiedzi.
function opponentMove() {
  opponentTimer = null
  const scored = allMoves(board.value, 'b').map(move => {
    const copy = board.value.map(row => row.slice())
    applyMove(copy, move)
    return { move, score: allMoves(copy, 'w').length }
  })
  const best = Math.min(...scored.map(s => s.score))
  const candidates = scored.filter(s => s.score === best)
  const { move } = candidates[Math.floor(Math.random() * candidates.length)]

  applyMove(board.value, move)
  lastMove.value = [toIndex(...move.from), toIndex(...move.to)]
  turn.value = 'w'

  if (allMoves(board.value, 'w').length === 0) {
    result.value = 'lose'
    if (!step.value.mustWin) markDone()
  }
}

function clearOpponentTimer() {
  if (opponentTimer) {
    clearTimeout(opponentTimer)
    opponentTimer = null
  }
}

function resetBoard() {
  clearOpponentTimer()
  board.value = parseBoard(step.value.board)
  selected.value = null
  turn.value = 'w'
  result.value = null
  feedback.value = ''
  lastMove.value = []
}

function goToStep(index) {
  stepIndex.value = index
  resetBoard()
}

function finish() {
  router.push(isLoggedIn ? '/home' : '/')
}

resetBoard()
onBeforeUnmount(clearOpponentTimer)
</script>

<style scoped>
.tutorial {
  max-width: 860px;
  margin: 0 auto;
  padding: 16px;
}

h2 {
  margin-bottom: 4px;
}

.step-count {
  margin-top: 0;
  color: #666;
}

.skip-link {
  color: #2e7d32;
}

.tutorial-panel {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  padding: 20px;
  border: 1px solid #4caf50;
  border-radius: 6px;
  background: #f1f8f1;
  text-align: left;
}

.lesson {
  flex: 1 1 320px;
}

.lesson h3 {
  margin-top: 0;
}

.lesson p {
  color: #333;
  line-height: 1.5;
}

.practice {
  flex: 0 1 300px;
  display: flex;
  flex-direction: column;
  align-items: center;
  margin: 0 auto;
}

.board {
  display: grid;
  border: 2px solid #555;
}

.cell {
  position: relative;
  box-sizing: border-box;
  cursor: pointer;
}

.cell--light {
  background-color: #d8e2dc;
}

.cell--dark {
  background-color: #84a59d;
}

.cell--last {
  box-shadow: inset 0 0 0 3px rgba(242, 204, 143, 0.6);
}

.cell--selected {
  box-shadow: inset 0 0 0 3px #f2cc8f;
}

.cell--legal {
  box-shadow: inset 0 0 0 3px #f28482;
}

.piece {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 70%;
  height: 70%;
  transform: translate(-50%, -50%);
  border-radius: 50%;
  box-shadow: 0 0 4px rgba(0, 0, 0, 0.3);
}

.piece.white {
  background-color: #fff;
  border: 2px solid #aaa;
}

.piece.black {
  background-color: #333;
  border: 2px solid #111;
}

.turn {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
}

.current-player-circle {
  display: inline-block;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  border: 2px solid #555;
}

.current-player-circle.white {
  background-color: #fff;
}

.current-player-circle.black {
  background-color: #333;
}

.status {
  min-height: 3em;
  margin: 12px 0 8px;
  text-align: center;
  line-height: 1.5;
}

.status--info {
  color: #555;
}

.status--success {
  color: #2e7d32;
  font-weight: bold;
}

.status--error {
  color: #c62828;
}

.reset-btn {
  padding: 6px 12px;
  background-color: #f28482;
  border: none;
  border-radius: 4px;
  color: #fff;
  cursor: pointer;
}

.reset-btn:hover {
  background-color: #e76f6f;
}

.step-buttons {
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-top: 20px;
}

.step-buttons button {
  padding: 8px 18px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
}

.next-btn {
  background-color: #4caf50;
  color: #fff;
  border: none;
}

.next-btn:hover:not(:disabled) {
  background-color: #388e3c;
}

.back-btn {
  background-color: #fff;
  color: #2e7d32;
  border: 1px solid #4caf50;
}

.back-btn:hover:not(:disabled) {
  background-color: #e8f5e9;
}

.step-buttons button:disabled {
  background-color: #ccc;
  border-color: #ccc;
  color: #fff;
  cursor: not-allowed;
}
</style>
