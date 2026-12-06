# rooms/views.py
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Count
from datetime import timedelta
from rest_framework.views import APIView

from .models import Room
from .serializers import (
    RoomSerializer, CreateRoomSerializer,
    JoinRoomSerializer, LeaveRoomSerializer
)

class CreateRoomView(generics.GenericAPIView):
    serializer_class = CreateRoomSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        room = ser.save()
        out = RoomSerializer(room, context={'request': request})
        return Response(out.data, status=status.HTTP_201_CREATED)

class PublicRoomsList(generics.ListAPIView):
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Room.objects.annotate(
            players_count=Count('players')
        ).filter(
            is_public=True,
            players_count__gte=1
        )

class RoomDetailView(generics.RetrieveAPIView):
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'code'
    queryset = Room.objects.all()

class JoinRoomView(generics.GenericAPIView):
    serializer_class = JoinRoomSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        room = ser.save()
        return Response(RoomSerializer(room).data)

class LeaveRoomView(generics.GenericAPIView):
    serializer_class = LeaveRoomSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ser = self.get_serializer(data=request.data)
        ser.is_valid(raise_exception=True)
        room = ser.save()
        return Response({"detail": f"left room {room.code}"})


class QuickMatchView(APIView):
    """
    Gra rankingowa: dołącza do czekającego rankingowego pokoju innego gracza,
    a jeśli takiego nie ma - tworzy nowy i czeka na przeciwnika.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        recent = timezone.now() - timedelta(minutes=10)
        room = (Room.objects
                .annotate(players_count=Count('players'))
                .filter(ranked=True, vs_ai=False, players_count=1,
                        closed_at__isnull=True, created_at__gte=recent)
                .exclude(players=user)
                .order_by('created_at')
                .first())
        if room:
            room.players.add(user)
            room.closed_at = timezone.now()
            room.save()
            color = 'white' if room.creator_color == 'black' else 'black'
            return Response({'code': room.code, 'color': color})

        room = Room.objects.create(host=user, ranked=True, is_public=False,
                                   width=6, height=6, creator_color='black')
        room.players.add(user)
        return Response({'code': room.code, 'color': 'black'}, status=status.HTTP_201_CREATED)


class GameInvitesView(generics.ListAPIView):
    """Zaproszenia do partii od znajomych, które jeszcze czekają."""
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        recent = timezone.now() - timedelta(minutes=30)
        return (Room.objects
                .annotate(players_count=Count('players'))
                .filter(invited_user=self.request.user, players_count=1,
                        closed_at__isnull=True, created_at__gte=recent))


class DeclineGameInviteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, code):
        Room.objects.filter(code=code, invited_user=request.user).update(invited_user=None)
        return Response({'status': 'declined'})
