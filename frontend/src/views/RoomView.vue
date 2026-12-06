<template>
    <div class="clobber-room-container" :class="`variant-${variant}`">
        <div class="clobber-room">
            <!-- Kto z kim gra i jakim kolorem (CR10) -->
            <div class="players-bar">
                <span class="player">
                    <span class="current-player-circle" :class="myColor"></span>
                    <strong>Ty</strong> grasz {{ colorName(myColor, 'instr') }}
                </span>
                <span class="vs">vs</span>
                <span class="player">
                    <span class="current-player-circle" :class="opponentColor"></span>
                    {{ opponentName }}
                </span>
            </div>

            <div v-if="status === 'waiting' || status === null" class="waiting">
                <template v-if="room && room.ranked">
                    <p class="waiting-title">Szukamy przeciwnika…</p>
                    <p>Gra zacznie się sama, gdy ktoś dołączy.</p>
                </template>
                <template v-else>
                    <p class="waiting-title">Czekamy na drugiego gracza…</p>
                    <p v-if="room && room.invited_user">
                        Wysłaliśmy zaproszenie do gracza <strong>{{ room.invited_user }}</strong>.
                    </p>
                    <p>Kod tej gry:</p>
                    <p class="big-code">{{ code }}</p>
                    <p class="small">Znajomy wpisuje go na stronie głównej w polu „Mam kod od znajomego”.</p>
                </template>
            </div>

            <template v-else>
                <!-- Wariant A: duży baner tury nad planszą (CR07) -->
                <div v-if="variant === 'A'" class="turn-banner" :class="turnKind">{{ turnText }}</div>

                <div class="board" :class="[{ 'board--frame': variant === 'B' }, variant === 'B' ? turnKind : '']" :style="{
                    gridTemplateColumns: `repeat(${cols}, ${tileSize}px)`,
                    width: `${cols * tileSize}px`,
                    height: `${rows * tileSize}px`
                }">
                    <div v-for="(cell, idx) in boardFlat" :key="idx" class="cell" :class="{
                        'cell--light': isLight(idx),
                        'cell--dark': !isLight(idx),
                        'cell--selected': idx === selectedIdx,
                        'cell--legal': legalMoves.includes(idx),
                        'cell--movable': myTurn && movable.includes(idx),
                        'cell--last-from': lastMoveIdx && idx === lastMoveIdx.from,
                        'cell--last-to': lastMoveIdx && idx === lastMoveIdx.to,
                        'cell--shake': idx === shakeIdx
                    }" @click="onCellClick(idx)">
                        <transition name="fade">
                            <div v-if="cell !== '_'" class="piece" :class="cell === 'w' ? 'white' : 'black'"
                                :style="pieceStyle(idx)"></div>
                        </transition>
                    </div>
                </div>

                <!-- CR08: informacja o niedozwolonym ruchu -->
                <p class="feedback" :class="{ visible: !!feedback }">{{ feedback || '-' }}</p>
            </template>

            <div class="room-buttons">
                <button class="help-button" @click="showRules = !showRules">
                    {{ showRules ? 'Ukryj zasady' : 'Zasady gry (?)' }}
                </button>
                <button @click="leaveRoom" class="leave-button">Opuść grę</button>
            </div>

            <!-- CR18: pomoc dostępna w trakcie gry -->
            <div v-if="showRules" class="rules">
                <ul>
                    <li>Każdy ruch to zbicie: przesuwasz swoją bierkę na sąsiednie pole z bierką przeciwnika.</li>
                    <li>Bić można w górę, w dół, w lewo i w prawo. Nie po skosie i nie na puste pole.</li>
                    <li>Gracze ruszają się na zmianę. Czarne zaczynają.</li>
                    <li>Kto w swojej kolejce nie ma żadnego zbicia, przegrywa.</li>
                </ul>
                <router-link to="/tutorial">Otwórz pełny samouczek</router-link>
            </div>
        </div>

        <div class="side">
            <!-- Wariant B: tura jako tekst + lista ruchów (CR06, CR07) -->
            <div v-if="variant === 'B' && status && status !== 'waiting'" class="moves-pane">
                <p class="now" :class="turnKind">Teraz: {{ turnShort }}</p>
                <h3>Ruchy</h3>
                <ol class="moves" ref="movesList">
                    <li v-for="(m, i) in moves" :key="i" :class="{ latest: i === moves.length - 1 }">
                        {{ m.who }}: {{ m.from }} → {{ m.to }}
                    </li>
                    <li v-if="!moves.length" class="empty">Jeszcze nikt się nie ruszył.</li>
                </ol>
            </div>

            <!-- CHAT PANE -->
            <div v-if="!isVsAi" class="chat-pane">
                <div class="chat-header">
                    <h3>Czat z przeciwnikiem</h3>
                    <button class="mute-btn" @click="settings.chatMuted = !settings.chatMuted">
                        {{ settings.chatMuted ? 'Włącz czat' : 'Wycisz' }}
                    </button>
                </div>
                <div class="messages">
                    <div v-if="settings.chatMuted" class="muted-info">
                        Czat jest wyciszony.<br />Możesz wysyłać szybkie reakcje poniżej.
                        <span v-if="hiddenCount"><br />Ukryte wiadomości: {{ hiddenCount }}</span>
                    </div>
                    <template v-else>
                        <div v-for="(msg, i) in chatMessages" :key="i"
                            :class="['message', msg.user === myUsername ? 'mine' : 'theirs']">
                            <div class="bubble">
                                <small class="sender">{{ msg.user }}</small>
                                <p>{{ msg.message }}</p>
                            </div>
                        </div>
                    </template>
                </div>
                <!-- CR21: szybkie emotki i krótkie wiadomości -->
                <div class="quick">
                    <button v-for="q in QUICK" :key="q" @click="sendChat(q)">{{ q }}</button>
                </div>
                <div v-if="!settings.chatMuted" class="chat-input">
                    <input v-model="chatInput" @keyup.enter="sendChat()" placeholder="Napisz wiadomość…" />
                    <button @click="sendChat()">Wyślij</button>
                </div>
            </div>
        </div>

        <!-- CR09: okno końca gry na środku ekranu (CR24: zmiana ELO) -->
        <div v-if="status === 'finished' && !resultClosed" class="modal-backdrop">
            <div class="modal">
                <h2 :class="iWon ? 'win' : 'lose'">{{ iWon ? 'Wygrana!' : 'Przegrana' }}</h2>
                <p>{{ resultText }}</p>
                <p v-if="myEloChange !== null" class="elo" :class="myEloChange >= 0 ? 'win' : 'lose'">
                    Ranking ELO: {{ myEloChange >= 0 ? '+' : '' }}{{ myEloChange }}
                    <HelpTip text="ELO to Twój poziom umiejętności. Rośnie po wygranej z innym graczem i spada po przegranej. Gry z komputerem go nie zmieniają." />
                </p>
                <div class="modal-buttons">
                    <button class="primary" @click="playAgain">Zagraj ponownie</button>
                    <button class="secondary" @click="leaveRoom">Wróć do menu</button>
                </div>
                <a href="#" class="small-link" @click.prevent="resultClosed = true">Zobacz planszę</a>
            </div>
        </div>
    </div>
</template>

<script>
import api from '@/api'
import { apiErrorMessage } from '@/apiErrors'
import { settings } from '@/settings'
import { sounds } from '@/sound'
import HelpTip from '@/components/HelpTip.vue'
import { BOT_LEVELS, playVsBot, createFriendGame, quickMatch, playChallenge } from '@/gameActions'

const QUICK = ['👋', '👍', '😀', '😮', '👏', 'Cześć!', 'Powodzenia!', 'Dobra gra!']
const COLOR_NAMES = {
    black: { instr: 'czarnymi', acc: 'czarną', nom: 'czarne' },
    white: { instr: 'białymi', acc: 'białą', nom: 'białe' },
}

export default {
    name: 'RoomView',
    components: { HelpTip },
    data() {
        return {
            QUICK,
            settings,
            code: this.$route.params.code,
            token: sessionStorage.getItem('token'),
            ws: null,
            room: null,
            board: [],          // 2D array of "_", "w", "b"
            rows: 0,
            cols: 0,
            current: null,      // kolor, który ma teraz ruch
            status: null,       // 'waiting' | 'playing' | 'finished'
            winner: null,
            eloChange: null,
            selectedIdx: null,
            legalMoves: [],
            tileSize: 60,
            myUsername: sessionStorage.getItem('username'),
            // track which color YOU are:
            myColor: this.$route.query.color,      // "white" or "black"
            lastMoveIdx: null,  // { from, to } - indeksy pól ostatniego ruchu
            anim: null,         // { to, dx, dy, running } - animacja przesunięcia (wariant A)
            moves: [],          // lista ruchów (wariant B)
            feedback: '',
            shakeIdx: null,
            showRules: false,
            resultClosed: false,
            chatWs: null,
            chatMessages: [],           // { username, message }
            hiddenCount: 0,
            chatInput: ''
        };
    },
    computed: {
        variant() {
            return settings.variants.game;
        },
        boardFlat() {
            return this.board.flat();
        },
        opponentColor() {
            return this.myColor === 'white' ? 'black' : 'white';
        },
        mySymbol() {
            return this.myColor === 'white' ? 'w' : 'b';
        },
        isVsAi() {
            return !!this.room?.vs_ai;
        },
        opponentName() {
            if (!this.room) return 'Przeciwnik';
            if (this.room.vs_ai) {
                const level = BOT_LEVELS.find(l => l.value === this.room.ai_level);
                return `Komputer (${(level?.label || 'łatwy').toLowerCase()})`;
            }
            return this.room.players.find(p => p !== this.myUsername) || 'Przeciwnik';
        },
        myTurn() {
            return this.status === 'playing' && this.current === this.myColor;
        },
        turnKind() {
            if (this.status !== 'playing') return 'turn-none';
            return this.myTurn ? 'turn-mine' : 'turn-theirs';
        },
        turnText() {
            if (this.status === 'finished') return 'Koniec gry';
            if (this.myTurn) return 'Twój ruch';
            return this.isVsAi ? 'Komputer myśli…' : `Ruch przeciwnika (${this.opponentName})`;
        },
        turnShort() {
            if (this.status === 'finished') return 'koniec gry';
            if (this.myTurn) return `Ty (${COLOR_NAMES[this.myColor]?.nom})`;
            return `${this.opponentName}`;
        },
        movable() {
            if (!this.myTurn) return [];
            return this.boardFlat
                .map((cell, idx) => (cell === this.mySymbol && this.calcLegalMoves(idx).length ? idx : null))
                .filter(idx => idx !== null);
        },
        iWon() {
            return !!this.winner && this.winner === this.myUsername;
        },
        resultText() {
            if (this.iWon) return `Przeciwnik (${this.opponentName}) nie ma już żadnego ruchu.`;
            return `${this.opponentName} wykonał ostatnie zbicie. Tobie nie został żaden ruch.`;
        },
        myEloChange() {
            if (!this.eloChange || !(this.myUsername in this.eloChange)) return null;
            return this.eloChange[this.myUsername];
        }
    },
    methods: {
        colorName(color, form) {
            return COLOR_NAMES[color]?.[form] || '';
        },
        authHeader() {
            if (this.token) api.defaults.headers.common['Authorization'] = `Token ${this.token}`;
        },
        async loadRoom() {
            try {
                this.authHeader();
                const { data } = await api.get(`rooms/details/${this.code}/`);
                this.room = data;
            } catch (err) {
                console.error('Nie udało się pobrać danych gry', err);
            }
        },
        connect() {
            const url = `${process.env.VUE_APP_WSROOM}/${this.code}/?token=${this.token}`;
            this.ws = new WebSocket(url);

            this.ws.onopen = () => {
                this.ws.send(JSON.stringify({ action: 'join' }));
            };

            this.ws.onmessage = ({ data }) => {
                const msg = JSON.parse(data);
                if (msg.type === 'state') {
                    this.applyState(msg);
                }
            };
        },

        applyState(msg) {
            const prevStatus = this.status;
            this.board = msg.board;
            this.rows = msg.board.length;
            this.cols = msg.board[0]?.length || 0;
            this.current = msg.current;
            this.status = msg.status;
            this.winner = msg.winner;
            this.eloChange = msg.elo_change;

            if (prevStatus !== 'playing' && msg.status === 'playing') {
                // gra właśnie się zaczęła - pobierz nazwę przeciwnika
                this.loadRoom();
                this.moves = [];
                this.lastMoveIdx = null;
            }

            if (msg.last_move) {
                this.showLastMove(msg.last_move);
            }

            if (prevStatus === 'playing' && msg.status === 'finished') {
                this.iWon ? sounds.win() : sounds.lose();
            }

            // reset selection and legal moves
            this.selectedIdx = null;
            this.legalMoves = [];
        },

        // CR06: podświetlenie (oba warianty), animacja (A) i lista ruchów (B)
        showLastMove(lastMove) {
            const [fr, fc] = lastMove.from;
            const [tr, tc] = lastMove.to;
            const from = fr * this.cols + fc;
            const to = tr * this.cols + tc;
            this.lastMoveIdx = { from, to };

            const mine = lastMove.player === this.myUsername;
            const who = mine ? 'Ty' : lastMove.player === 'Clobber-bot' ? 'Komputer' : lastMove.player;
            this.moves.push({ who, from: this.cellName(fr, fc), to: this.cellName(tr, tc) });
            this.$nextTick(() => {
                const list = this.$refs.movesList;
                if (list) list.scrollTop = list.scrollHeight;
            });

            if (!mine) sounds.move();

            if (this.variant === 'A' && settings.animationsOn) {
                this.anim = { to, dx: (fc - tc) * this.tileSize, dy: (fr - tr) * this.tileSize, running: false };
                this.$nextTick(() => {
                    requestAnimationFrame(() => requestAnimationFrame(() => {
                        if (this.anim && this.anim.to === to) this.anim.running = true;
                    }));
                });
            } else {
                this.anim = null;
            }
        },

        cellName(r, c) {
            return `${String.fromCharCode(65 + c)}${r + 1}`;
        },

        pieceStyle(idx) {
            if (!this.anim || this.anim.to !== idx) return {};
            if (!this.anim.running) {
                return {
                    transform: `translate(calc(-50% + ${this.anim.dx}px), calc(-50% + ${this.anim.dy}px))`,
                    transition: 'none'
                };
            }
            return { transition: 'transform 0.4s ease' };
        },

        isLight(idx) {
            const r = Math.floor(idx / this.cols);
            const c = idx % this.cols;
            return (r + c) % 2 === 0;
        },

        calcLegalMoves(srcIdx) {
            const moves = [];
            const r0 = Math.floor(srcIdx / this.cols);
            const c0 = srcIdx % this.cols;
            const dirs = [
                [-1, 0], [1, 0], [0, -1], [0, 1]
            ];
            const me = this.mySymbol;

            for (const [dr, dc] of dirs) {
                const nr = r0 + dr, nc = c0 + dc;
                if (nr < 0 || nr >= this.rows || nc < 0 || nc >= this.cols) continue;
                const occ = this.board[nr][nc];
                if (occ !== '_' && occ !== me) {
                    moves.push(nr * this.cols + nc);
                }
            }
            return moves;
        },

        // CR08: każdy niedozwolony ruch dostaje odpowiedź
        reject(idx, text) {
            this.feedback = text;
            sounds.invalid();
            if (this.variant === 'A') {
                this.shakeIdx = idx;
                setTimeout(() => { if (this.shakeIdx === idx) this.shakeIdx = null; }, 400);
            }
        },

        onCellClick(idx) {
            if (this.status !== 'playing') return;
            if (this.current !== this.myColor) {
                this.reject(idx, this.isVsAi ? 'Poczekaj, komputer wykonuje ruch.' : 'Poczekaj, teraz ruch przeciwnika.');
                return;
            }

            const val = this.boardFlat[idx];
            const myPiece = `swoją bierkę (${this.colorName(this.myColor, 'acc')})`;

            if (this.selectedIdx === idx) {
                this.selectedIdx = null;
                this.legalMoves = [];
                this.feedback = '';
                return;
            }

            if (this.selectedIdx !== null && this.legalMoves.includes(idx)) {
                const fromR = Math.floor(this.selectedIdx / this.cols);
                const fromC = this.selectedIdx % this.cols;
                const toR = Math.floor(idx / this.cols);
                const toC = idx % this.cols;
                this.feedback = '';
                this.sendMove([fromR, fromC], [toR, toC]);
                this.selectedIdx = null;
                this.legalMoves = [];
                return;
            }

            if (val === this.mySymbol) {
                const targets = this.calcLegalMoves(idx);
                if (!targets.length) {
                    this.selectedIdx = null;
                    this.legalMoves = [];
                    this.reject(idx, 'Ta bierka nie ma obok siebie bierki przeciwnika, więc nie może się ruszyć.');
                    return;
                }
                this.selectedIdx = idx;
                this.legalMoves = targets;
                this.feedback = '';
                return;
            }

            if (this.selectedIdx === null) {
                this.reject(idx, val === '_'
                    ? `To pole jest puste. Najpierw kliknij ${myPiece}.`
                    : `To bierka przeciwnika. Najpierw kliknij ${myPiece}.`);
                return;
            }

            const sr = Math.floor(this.selectedIdx / this.cols), sc = this.selectedIdx % this.cols;
            const r = Math.floor(idx / this.cols), c = idx % this.cols;
            if (val === '_') {
                this.reject(idx, 'Na puste pole nie można przejść, każdy ruch musi być zbiciem.');
            } else if (Math.abs(sr - r) === 1 && Math.abs(sc - c) === 1) {
                this.reject(idx, 'Po skosie nie wolno bić.');
            } else {
                this.reject(idx, 'Bić można tylko sąsiednią bierkę: w górę, w dół, w lewo lub w prawo.');
            }
        },

        sendMove(fromArr, toArr) {
            if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;
            this.ws.send(JSON.stringify({
                action: 'move',
                from: fromArr,
                to: toArr
            }));
        },
        connectChat() {
            const chatUrl =
                `${process.env.VUE_APP_WSROOMCHAT}/${this.code}/?token=${this.token}`
            this.chatWs = new WebSocket(chatUrl)
            this.chatWs.onmessage = ({ data }) => {
                const { user, message } = JSON.parse(data)
                this.chatMessages.push({ user, message })
                if (settings.chatMuted && user !== this.myUsername) this.hiddenCount++
                this.$nextTick(() => {
                    const container = this.$el.querySelector('.messages')
                    if (container) container.scrollTop = container.scrollHeight
                })
            }
        },
        sendChat(text = this.chatInput.trim()) {
            if (!text || this.chatWs?.readyState !== WebSocket.OPEN) return
            this.chatWs.send(JSON.stringify({ message: text }))
            if (text === this.chatInput.trim()) this.chatInput = ''
        },
        async leaveQuietly() {
            try {
                this.authHeader();
                await api.post('/rooms/leave/', { code: this.code });
            } catch (err) {
                console.warn('Leave room:', err.response?.data || err.message);
            }
            this.ws?.close();
            this.chatWs?.close();
        },
        // CR09: "Zagraj ponownie" - nowa partia tego samego rodzaju
        async playAgain() {
            const room = this.room;
            await this.leaveQuietly();
            if (!room) return this.$router.push('/home');
            if (room.challenge) return playChallenge(room.challenge);
            if (room.vs_ai) return playVsBot(room.ai_level, room.width, room.height);
            if (room.ranked) return quickMatch();
            const opponent = room.players.find(p => p !== this.myUsername) || '';
            return createFriendGame(opponent, room.width, room.height);
        },
        async leaveRoom() {
            try {
                this.authHeader();

                await api.post('/rooms/leave/', {
                    code: this.code
                });

                // Clean up WebSocket connection
                this.ws?.close();
                this.chatWs?.close()
                // Navigate away
                this.$router.push('/home');

            } catch (err) {
                console.error('Leave room error:', err.response?.data || err.message);
                alert(apiErrorMessage(err, 'Nie udało się opuścić gry.'));
            }
        }
    },
    watch: {
        'settings.chatMuted'(muted) {
            if (!muted) this.hiddenCount = 0;
        }
    },
    mounted() {
        this.loadRoom();
        this.connect();
        this.connectChat()
    },
    beforeUnmount() {
        this.ws?.close();
        this.chatWs?.close()
    }
};
</script>

<style scoped>
.clobber-room-container {
    display: flex;
    align-items: flex-start;
    justify-content: center;
    gap: 16px;
    padding: 20px;
}

.clobber-room {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin: 20px;
}

.players-bar {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 14px;
    font-size: 1.1rem;
    color: #333;
}

.player {
    display: flex;
    align-items: center;
    gap: 8px;
}

.vs {
    color: #999;
}

.turn-banner {
    margin-bottom: 12px;
    padding: 10px 28px;
    border-radius: 24px;
    font-size: 1.3rem;
    font-weight: bold;
    transition: background-color 0.3s;
}

.turn-banner.turn-mine {
    background: #4caf50;
    color: #fff;
}

.turn-banner.turn-theirs,
.turn-banner.turn-none {
    background: #e0e0e0;
    color: #555;
}

.board {
    display: grid;
    border: 2px solid #555;
    box-sizing: content-box;
}

/* Wariant B: ramka planszy w kolorze tury */
.board--frame {
    border-width: 6px;
}

.board--frame.turn-mine {
    border-color: #4caf50;
}

.board--frame.turn-theirs,
.board--frame.turn-none {
    border-color: #bbb;
}

.cell {
    position: relative;
    cursor: pointer;
    box-sizing: border-box;
}

.cell--light {
    background-color: #d8e2dc;
}

.cell--dark {
    background-color: #84a59d;
}

.cell--movable:hover {
    box-shadow: inset 0 0 0 3px rgba(242, 204, 143, 0.8);
}

.cell--selected {
    outline: 3px solid #f2cc8f;
}

.cell--legal {
    box-shadow: inset 0 0 0 3px #f28482;
}

/* Ostatni ruch: wariant A delikatnie, wariant B wyraźnie */
.variant-A .cell--last-from,
.variant-A .cell--last-to {
    background-image: linear-gradient(rgba(242, 204, 143, 0.45), rgba(242, 204, 143, 0.45));
}

.variant-B .cell--last-from {
    box-shadow: inset 0 0 0 3px #f2cc8f;
    background-image: repeating-linear-gradient(45deg, rgba(242, 204, 143, 0.5) 0 6px, transparent 6px 12px);
}

.variant-B .cell--last-to {
    box-shadow: inset 0 0 0 4px #e9a23b;
}

.cell--shake {
    animation: shake 0.35s;
}

@keyframes shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-5px); }
    75% { transform: translateX(5px); }
}

.piece {
    position: absolute;
    top: 50%;
    left: 50%;
    width: 70%;
    height: 70%;
    transform: translate(-50%, -50%);
    border-radius: 50%;
    z-index: 1;
}

.piece.white {
    background-color: #fff;
    border: 2px solid #aaa;
}

.piece.black {
    background-color: #333;
    border: 2px solid #111;
}

.fade-enter-active,
.fade-leave-active {
    transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
    opacity: 0;
}

.feedback {
    min-height: 1.4em;
    margin: 10px 0 0;
    color: #c62828;
    visibility: hidden;
}

.feedback.visible {
    visibility: visible;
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

.waiting {
    margin: 20px;
    padding: 20px 30px;
    border: 1px solid #4caf50;
    border-radius: 6px;
    background: #f1f8f1;
    color: #333;
}

.waiting-title {
    font-size: 1.2rem;
    font-style: italic;
    color: #666;
}

.big-code {
    margin: 4px 0;
    font-size: 2rem;
    font-weight: bold;
    letter-spacing: 4px;
    color: #2e7d32;
}

.small {
    font-size: 0.85rem;
    color: #666;
}

.room-buttons {
    display: flex;
    gap: 10px;
}

.leave-button,
.help-button {
    margin: 16px 0;
    padding: 8px 16px;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
}

.leave-button {
    background: #f28482;
}

.leave-button:hover {
    background: #e76f6f;
}

.help-button {
    background: #4caf50;
}

.help-button:hover {
    background: #388e3c;
}

.rules {
    max-width: 420px;
    padding: 12px 16px;
    border: 1px solid #4caf50;
    border-radius: 6px;
    background: #f1f8f1;
    text-align: left;
    color: #333;
}

.rules ul {
    margin: 0 0 8px;
    padding-left: 18px;
}

.rules li {
    margin-bottom: 4px;
}

.rules a {
    color: #2e7d32;
}

.side {
    display: flex;
    flex-direction: column;
    gap: 16px;
}

.moves-pane {
    width: 300px;
    border: 1px solid #ccc;
    border-radius: 6px;
    text-align: left;
}

.moves-pane h3 {
    margin: 0;
    padding: 8px;
    background: #f5f5f5;
    border-bottom: 1px solid #ddd;
}

.now {
    margin: 0;
    padding: 12px;
    font-size: 1.2rem;
    font-weight: bold;
}

.now.turn-mine {
    background: #4caf50;
    color: #fff;
}

.now.turn-theirs,
.now.turn-none {
    background: #e0e0e0;
    color: #555;
}

.moves {
    max-height: 180px;
    overflow-y: auto;
    margin: 0;
    padding: 8px 8px 8px 32px;
}

.moves li {
    margin-bottom: 2px;
    color: #555;
}

.moves li.latest {
    font-weight: bold;
    color: #333;
}

.moves li.empty {
    list-style: none;
    margin-left: -24px;
    font-style: italic;
}

.chat-pane {
    width: 300px;
    display: flex;
    flex-direction: column;
    height: 400px;
    border: 1px solid #ccc;
    border-radius: 6px;
    overflow: hidden;
}

.chat-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px;
    background: #f5f5f5;
    border-bottom: 1px solid #ddd;
}

.chat-header h3 {
    margin: 0;
    font-size: 1rem;
}

.mute-btn {
    padding: 4px 10px;
    background: #fff;
    color: #2e7d32;
    border: 1px solid #4caf50;
    border-radius: 4px;
    cursor: pointer;
    font-size: 0.85rem;
}

.mute-btn:hover {
    background: #e8f5e9;
}

.messages {
    flex: 1;
    padding: 3px;
    overflow-y: auto;
    background: #fafafa;
}

.muted-info {
    margin-top: 40px;
    color: #888;
    font-style: italic;
    font-size: 0.9rem;
}

.message {
    display: flex;
    align-items: flex-start;
    margin-bottom: 4px;
}

.message.mine {
    justify-content: flex-end;
}

.message.theirs {
    justify-content: flex-start;
}

.bubble {
    width: 55%;
    max-width: 80%;
    padding: 3px 3px;
    border-radius: 12px;
    background: #e0e0e0;
    position: relative;
    display: inline-block;
    line-height: 1;
}

.message.mine .bubble {
    background: #a5d6a7;
}

.sender {
    display: block;
    font-size: 0.7rem;
    color: #555;
    margin-bottom: 2px;
}

.quick {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    padding: 6px;
    border-top: 1px solid #ddd;
    background: #fff;
}

.quick button {
    padding: 4px 8px;
    background: #f1f8f1;
    border: 1px solid #c8e6c9;
    border-radius: 12px;
    cursor: pointer;
    font-size: 0.85rem;
}

.quick button:hover {
    background: #e3f2e4;
}

.chat-input {
    display: flex;
    border-top: 1px solid #ddd;
}

.chat-input input {
    flex: 1;
    border: none;
    padding: 8px;
    font-size: 0.9rem;
}

.chat-input input:focus {
    outline: none;
}

.chat-input button {
    border: none;
    background: #2e7d32;
    color: white;
    padding: 0 16px;
    cursor: pointer;
}

.chat-input button:hover {
    background: #27672a;
}

.modal-backdrop {
    position: fixed;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: rgba(0, 0, 0, 0.35);
    z-index: 100;
}

.modal {
    width: 360px;
    padding: 28px;
    background: #fff;
    border-radius: 10px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
}

.modal h2 {
    margin-top: 0;
    font-size: 2rem;
}

.win {
    color: #2e7d32;
}

.lose {
    color: #c62828;
}

.elo {
    font-size: 1.2rem;
    font-weight: bold;
}

.modal-buttons {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin: 20px 0 12px;
}

.modal-buttons button {
    padding: 12px;
    border-radius: 6px;
    font-size: 1.05rem;
    cursor: pointer;
}

.modal-buttons .primary {
    background: #4caf50;
    color: #fff;
    border: none;
}

.modal-buttons .primary:hover {
    background: #388e3c;
}

.modal-buttons .secondary {
    background: #fff;
    color: #2e7d32;
    border: 1px solid #4caf50;
}

.modal-buttons .secondary:hover {
    background: #e8f5e9;
}

.small-link {
    color: #666;
    font-size: 0.9rem;
}
</style>
