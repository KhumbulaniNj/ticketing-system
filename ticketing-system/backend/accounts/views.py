from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.core.cache import cache
from .models import User
from .serializers import (
    UserSerializer,
    LoginSerializer,
    RegisterSerializer,
    CreateSupportSerializer,
    UserListSerializer,
)
from .permissions import IsAdmin

LOGIN_RATE_LIMIT = 5
LOGIN_RATE_WINDOW = 900  # 15 minutes in seconds


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    ip = request.META.get('REMOTE_ADDR', '') or 'unknown'
    key = f'login_attempts_{ip}'
    attempts = cache.get(key, 0)
    if attempts >= LOGIN_RATE_LIMIT:
        return Response(
            {'detail': 'Too many login attempts. Try again later.'},
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )
    serializer = LoginSerializer(data=request.data, context={'request': request})
    if not serializer.is_valid():
        cache.set(key, attempts + 1, LOGIN_RATE_WINDOW)
        from rest_framework.views import exception_handler as drf_exception_handler
        from rest_framework.views import set_rollback
        set_rollback(True)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    cache.delete(key)
    from django.contrib.auth import login
    login(request, serializer.validated_data['user'])
    return Response(UserSerializer(serializer.validated_data['user']).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    from django.contrib.auth import logout
    logout(request)
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    from django.contrib.auth import login
    # Required when multiple AUTHENTICATION_BACKENDS (e.g. ModelBackend + Guardian)
    backend = 'django.contrib.auth.backends.ModelBackend'
    login(request, user, backend=backend)
    return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user_view(request):
    return Response(UserSerializer(request.user).data)


class UserListView(generics.ListAPIView):
    permission_classes = [IsAdmin]
    queryset = User.objects.all().order_by('-date_joined')
    serializer_class = UserListSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['role', 'is_active']


class CreateSupportView(generics.CreateAPIView):
    permission_classes = [IsAdmin]
    serializer_class = CreateSupportSerializer


@api_view(['PATCH'])
@permission_classes([IsAdmin])
def toggle_user_active(request, pk):
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)
    if user == request.user:
        return Response(
            {'detail': 'You cannot deactivate your own account.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    if user.role == User.Role.ADMIN:
        return Response(
            {'detail': 'Cannot deactivate an admin account.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    user.is_active = not user.is_active
    user.save()
    return Response(UserListSerializer(user).data)
