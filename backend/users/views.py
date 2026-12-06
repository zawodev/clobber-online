# users/views.py
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.urls import reverse
from django.core.mail import send_mail
from django.conf import settings
from rest_framework import generics, status, permissions
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from django.db import IntegrityError
from rest_framework.views import APIView
from django.db.models import Q
from difflib import SequenceMatcher
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import serializers, status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import FriendRequest, User, EmailToken
from .serializers import FriendSerializer, RegisterSerializer, UserSerializer, FriendRequestSerializer, \
    IncomingFriendRequestSerializer, AvatarUploadSerializer

# import Token
from rest_framework.authtoken.models import Token



class CurrentUserView(generics.RetrieveAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class ObtainTokenFromSessionView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # jeśli nie ma tokena, tworzymy
        token, _ = Token.objects.get_or_create(user=request.user)
        return Response({'token': token.key})


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            return Response(
                {"error": "username or email already exists"},
                status=status.HTTP_400_BAD_REQUEST
            )


class ConfirmEmailView(generics.GenericAPIView):
    def get(self, request, token):
        try:
            et = EmailToken.objects.get(token=token)
            et.user.email_confirmed = True
            et.user.save()
            return Response({'status': 'email confirmed'})
        except EmailToken.DoesNotExist:
            return Response({'error': 'invalid token'}, status=status.HTTP_400_BAD_REQUEST)


def find_user_by_login(login):
    """Szuka konta po nazwie użytkownika albo adresie e-mail."""
    if not login:
        return None
    return User.objects.filter(Q(username=login) | Q(email=login)).first()


class LoginView(generics.GenericAPIView):
    def post(self, request):
        u = request.data.get('username')
        p = request.data.get('password')
        user = authenticate(username=u, password=p)
        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({'token': token.key, 'username': user.username})
        # precyzyjny komunikat: brak konta vs złe hasło (UX: użytkownik wie co poprawić)
        if find_user_by_login(u) is None:
            return Response({'error': 'no such account'}, status=status.HTTP_400_BAD_REQUEST)
        return Response({'error': 'wrong password'}, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetRequestView(APIView):
    """
    Krok 1 resetu hasła: wysyła e-mail z linkiem do zmiany hasła.
    Bez serwera SMTP (EMAIL_BACKEND = console) wiadomość trafia do konsoli backendu.
    Odpowiedź jest zawsze taka sama, żeby nie zdradzać, czy konto istnieje.
    """
    def post(self, request):
        user = find_user_by_login(request.data.get('login'))
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = f"{settings.FRONTEND_URL}/reset-password/confirm?uid={uid}&token={token}"
            send_mail(
                'Clobber Online - zmiana hasła',
                f'Cześć {user.username}!\n\n'
                f'Aby ustawić nowe hasło, otwórz link:\n{link}\n\n'
                'Jeśli to nie Ty prosiłeś o zmianę hasła, zignoruj tę wiadomość.',
                None,
                [user.email],
            )
            print(f"password reset link: {link}")
        return Response({'status': 'sent'})


class PasswordResetConfirmView(APIView):
    """
    Krok 2 resetu hasła: sprawdza link z e-maila i ustawia nowe hasło.
    Bez pola new_password tylko sprawdza, czy link jest ważny.
    """
    def post(self, request):
        try:
            uid = force_str(urlsafe_base64_decode(request.data.get('uid') or ''))
            user = User.objects.get(pk=uid)
        except (ValueError, TypeError, OverflowError, User.DoesNotExist):
            user = None
        if user is None or not default_token_generator.check_token(user, request.data.get('token') or ''):
            return Response({'error': 'invalid token'}, status=status.HTTP_400_BAD_REQUEST)

        if 'new_password' not in request.data:
            return Response({'status': 'valid'})

        new_password = request.data.get('new_password') or ''
        try:
            validate_password(new_password, user)
        except DjangoValidationError as e:
            return Response({'error': e.messages[0]}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(new_password)
        user.save()  # zmiana hasła unieważnia też ten link
        return Response({'status': 'password changed'})


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        if not user.check_password(request.data.get('old_password') or ''):
            return Response({'error': 'wrong password'}, status=status.HTTP_400_BAD_REQUEST)
        new_password = request.data.get('new_password') or ''
        try:
            validate_password(new_password, user)
        except DjangoValidationError as e:
            return Response({'error': e.messages[0]}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(new_password)
        user.save()
        return Response({'status': 'password changed'})


class ChangeUsernameView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        new_username = (request.data.get('username') or '').strip()
        if not new_username:
            return Response({'error': 'username required'}, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(username=new_username).exclude(pk=request.user.pk).exists():
            return Response({'error': 'username already taken'}, status=status.HTTP_400_BAD_REQUEST)
        request.user.username = new_username
        request.user.save()
        return Response({'username': new_username})


class ProfileView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    lookup_field = 'username'
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]


class AvatarUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AvatarUploadSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class FriendAddView(generics.GenericAPIView):
    serializer_class = FriendSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        friend_name = request.data.get('friend_username')
        try:
            f = User.objects.get(username=friend_name)
            request.user.friends.add(f)
            return Response({'status': 'friend added'})
        except User.DoesNotExist:
            return Response({'error': 'no such user'}, status=status.HTTP_404_NOT_FOUND)


class SendFriendRequestView(generics.CreateAPIView):
    serializer_class = FriendRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request
        return ctx

    def perform_create(self, serializer):
        to_username = self.request.data.get('to_username')
        to_user = User.objects.get(username=to_username)
        serializer.save(from_user=self.request.user, to_user=to_user)


class IncomingFriendRequestsView(generics.ListAPIView):
    serializer_class = IncomingFriendRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return FriendRequest.objects.filter(to_user=self.request.user)


class RespondFriendRequestView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        action = request.data.get('action')  # "accept" lub "decline"
        try:
            fr = FriendRequest.objects.get(pk=pk, to_user=request.user)
        except FriendRequest.DoesNotExist:
            return Response({'error': 'no such request'}, status=404)

        if action == 'accept':
            request.user.friends.add(fr.from_user)
            fr.from_user.friends.add(request.user)
            fr.delete()
            return Response({'status': 'accepted'})
        elif action == 'decline':
            fr.delete()
            return Response({'status': 'declined'})
        else:
            return Response({'error': 'invalid action'}, status=400)


class UserSearchView(APIView):
    """
    Podpowiedzi przy szukaniu gracza: najpierw nazwy zaczynające się od wpisanego tekstu,
    potem zawierające go, a na końcu podobne (literówki), np. "zawodve" -> "zawodev".
    """
    permission_classes = [IsAuthenticated]
    LIMIT = 8
    MIN_SIMILARITY = 0.5

    def get(self, request):
        query = (request.query_params.get('q') or '').strip().lower()
        if not query:
            return Response([])
        scored = []
        for user in User.objects.exclude(pk=request.user.pk).only('username', 'elo', 'avatar'):
            name = user.username.lower()
            if name == query:
                score = 3
            elif name.startswith(query):
                score = 2
            elif query in name:
                score = 1
            else:
                score = SequenceMatcher(None, query, name).ratio()
                if score < self.MIN_SIMILARITY:
                    continue
            scored.append((score, user))
        scored.sort(key=lambda item: (-item[0], item[1].username.lower()))
        users = [user for _, user in scored[:self.LIMIT]]
        return Response(FriendSerializer(users, many=True, context={'request': request}).data)
