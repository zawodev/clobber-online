import asyncio
import random
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth import get_user_model
from .models import Game, GameResult
from rooms.models import Room
from django.utils import timezone

User = get_user_model()

AI_DELAY_SECONDS = 0.8

class GameConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.code = self.scope['url_route']['kwargs']['code']
        self.group_name = f"game_{self.code}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content):
        action = content.get('action')
        user = self.scope['user']
        
        if action == 'join':
            await database_sync_to_async(self._init_game)(user)
            await self.group_send_state()
        elif action == 'move':
            frm, to = tuple(content['from']), tuple(content['to'])
            moved = await database_sync_to_async(self._handle_move)(user, frm, to)
            if moved:
                await self.group_send_state(
                    last_move={'player': user.username, 'from': frm, 'to': to}
                )
                if moved == 'ai_turn':
                    # osobne zadanie, żeby stan po ruchu gracza dotarł do niego od razu
                    asyncio.create_task(self._ai_turn())
            else:
                await self.group_send_state()  # nie nadpisujemy last_move przy invalid move (niby można? idk)

    async def _ai_turn(self):
        # bot "myśli" chwilę, żeby gracz zdążył zobaczyć swój ruch i ruch bota osobno
        await asyncio.sleep(AI_DELAY_SECONDS)
        ai_move = await database_sync_to_async(self._do_ai_move)()
        await self.group_send_state(last_move=ai_move)

    def _init_game(self, user):
        room = Room.objects.get(code=self.code)
        room.players.add(user)
        game, created = Game.objects.get_or_create(
            room=room,
            defaults={
                'board': self._make_initial_board(room),
                'current': None,
                'status': 'waiting'
            }
        )
        players = list(room.players.all())
        if game.status != 'playing' and (len(players) == 2 or room.vs_ai):

            if room.challenge:
                game.board = room.challenge.board
            else:
                game.board = self._make_initial_board(room)

            game.status = 'playing'
            # game.current = room.host
            if room.creator_color == 'black':
                game.current = room.host
            else:
                opponent = next(p for p in players if p != room.host)
                game.current = opponent
            game.save()

    def _make_initial_board(self, room):
        h, w = room.height, room.width
        return [
            ['b' if (r + c) % 2 == 0 else 'w' for c in range(w)]
            for r in range(h)
        ]

    def _handle_move(self, user, frm, to):
        room = Room.objects.get(code=self.code)
        game = Game.objects.get(room=room)
        if game.status != 'playing' or game.current != user:
            return False

        board = game.board
        h, w = room.height, room.width

        # sprawdzenie granic i kierunku
        if not (0 <= frm[0] < h and 0 <= frm[1] < w and 0 <= to[0] < h and 0 <= to[1] < w):
            return False
        
        # user_color = 'b' if user == room.host else 'w'
        
        if room.creator_color == 'black':
            user_color = 'b' if user == room.host else 'w'
        else:
            user_color = 'w' if user == room.host else 'b'
        
        me = board[frm[0]][frm[1]]
        tgt = board[to[0]][to[1]]
        dr, dc = abs(frm[0] - to[0]), abs(frm[1] - to[1])
        if me != user_color or tgt == '_' or tgt == user_color or (dr+dc) != 1:
            return False

        # bicie
        board[to[0]][to[1]] = me
        board[frm[0]][frm[1]] = '_'
        game.board = board
        game.save()

        # jeśli AI: ruch bota wykona się po krótkim opóźnieniu (patrz receive_json)
        if room.vs_ai:
            ai_color = self._ai_color(room)
            if not self._all_moves(board, ai_color, room):
                # bot nie ma ruchu -> gracz wygrywa
                self._finish_vs_ai(game, room, player_won=True)
                return True
            game.current = None  # tura bota
            game.save()
            return 'ai_turn'
    
        # PvP: zmiana tury
        players   = list(room.players.all())
        next_user = players[0] if players[1] == user else players[1]
        game.current = next_user
    
        # koniec gry, jeśli next_user nie może się ruszyć
        if not self._has_any_move(board, next_user, room):
            game.status  = 'finished'
            game.winner  = user
            game.current = None
    
            # aktualizacja statystyk i ELO (tylko partie z ludźmi zmieniają ELO)
            loser = next_user
            delta = self._elo_delta(user, loser)
            user.wins    += 1
            user.elo     += delta
            loser.losses += 1
            loser.elo    -= delta
            user.save()
            loser.save()
            GameResult.objects.create(game=game, winner=user, loser=loser, elo_delta=delta)
    
        game.save()
        
        return True

    def _has_any_move(self, board, user, room):
        if user is None:
            return False

        if room.creator_color == 'black':
            color = 'b' if user == room.host else 'w'
        else:
            color = 'w' if user == room.host else 'b'
        
        for r in range(room.height):
            for c in range(room.width):
                if board[r][c] == color:
                    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                        rr, cc = r+dr, c+dc
                        if 0 <= rr < room.height and 0 <= cc < room.width:
                            if board[rr][cc] not in ('_', color):
                                return True
        return False

    @staticmethod
    def _elo_delta(winner, loser, k=32):
        expected = 1 / (1 + 10 ** ((loser.elo - winner.elo) / 400))
        return max(1, round(k * (1 - expected)))

    @staticmethod
    def _ai_color(room):
        return 'w' if room.creator_color == 'black' else 'b'

    @staticmethod
    def _all_moves(board, color, room):
        moves = []
        for r in range(room.height):
            for c in range(room.width):
                if board[r][c] == color:
                    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                        rr, cc = r+dr, c+dc
                        if 0 <= rr < room.height and 0 <= cc < room.width:
                            if board[rr][cc] not in ('_', color):
                                moves.append(((r, c), (rr, cc)))
        return moves

    def _choose_ai_move(self, board, room, ai_color, moves):
        level = room.ai_level
        # łatwy: losowo; średni: co drugi ruch losowo; trudny: zawsze "najlepszy" ruch
        if level == 'easy' or (level == 'medium' and random.random() < 0.5):
            return random.choice(moves)
        player_color = 'b' if ai_color == 'w' else 'w'

        def score(move):
            frm, to = move
            copy = [row[:] for row in board]
            copy[to[0]][to[1]] = ai_color
            copy[frm[0]][frm[1]] = '_'
            # jak najmniej ruchów dla gracza, jak najwięcej dla bota
            return (len(self._all_moves(copy, player_color, room)),
                    -len(self._all_moves(copy, ai_color, room)))

        best = min(score(m) for m in moves)
        return random.choice([m for m in moves if score(m) == best])

    def _finish_vs_ai(self, game, room, player_won):
        host = room.host
        game.status = 'finished'
        game.current = None
        if player_won:
            game.winner = host
            host.wins += 1
            GameResult.objects.create(game=game, winner=host, loser=None)
        else:
            game.winner = None  # brak usera, AI nie jest modelem User
            host.losses += 1
            GameResult.objects.create(game=game, winner=None, loser=host)
        host.save()
        game.save()

    def _do_ai_move(self):
        room = Room.objects.get(code=self.code)
        game = Game.objects.get(room=room)
        if game.status != 'playing' or game.current is not None:
            return None
        board    = game.board
        ai_color = self._ai_color(room)
        moves    = self._all_moves(board, ai_color, room)

        if not moves:
            # AI nie ma ruchu → host wygrał
            self._finish_vs_ai(game, room, player_won=True)
            return None

        frm, to = self._choose_ai_move(board, room, ai_color, moves)
        board[to[0]][to[1]] = ai_color
        board[frm[0]][frm[1]] = '_'
        game.board = board
        last_move = {'player': 'Clobber-bot', 'from': frm, 'to': to}

        # teraz sprawdźmy, czy host ma jeszcze ruchy
        if not self._has_any_move(board, room.host, room):
            # host nie ma ruchu → AI wygrywa
            self._finish_vs_ai(game, room, player_won=False)
            return last_move

        # normalny ciąg: oddajemy turę hostowi
        game.current = room.host
        game.save()
        return last_move

    async def group_send_state(self, last_move=None):
        data = await database_sync_to_async(self._get_state_data)(last_move)
        event = {'type': 'game_state', **data}
        await self.channel_layer.group_send(self.group_name, event)

    def _get_state_data(self, last_move):
        room = Room.objects.get(code=self.code)
        game = Game.objects.get(room=room)
        mapped = [
            [cell if cell in ('b', 'w') else '_' for cell in row]
            for row in game.board
        ]

        bot_color = 'white' if room.creator_color == 'black' else 'black'
        if game.current:
            if game.current == room.host:
                current_color = room.creator_color
            else:
                current_color = bot_color
        elif room.vs_ai and game.status == 'playing':
            current_color = bot_color  # bot "myśli"
        else:
            current_color = None

        # zmiana ELO po zakończonej partii z człowiekiem
        elo_change = None
        if game.status == 'finished' and not room.vs_ai:
            result = game.results.order_by('-played_at').first()
            if result and result.winner and result.loser:
                elo_change = {
                    result.winner.username: result.elo_delta,
                    result.loser.username: -result.elo_delta,
                }

        return {
            #'current': game.current.username if game.current else None,
            'current': current_color,
            'status': game.status,
            'last_move': last_move,
            'winner': game.winner.username if game.winner else None,
            'board': mapped,
            'elo_change': elo_change,
        }

    async def game_state(self, event):
        resp = {
            'type': 'state',
            'current': event['current'],
            'status': event['status'],
            'last_move': event['last_move'],
            'winner': event.get('winner'),
            'board': event['board'],
            'elo_change': event.get('elo_change'),
        }
        await self.send_json(resp)

