from __future__ import annotations

from django.db.models import Q
from rest_framework import generics, permissions, status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken, TokenError

from apps.common.api import success_response
from apps.common.pagination import StandardPagination
from apps.common.permissions import IsAdminRole
from apps.users.models import User
from apps.users.serializers import (
    LoginSerializer,
    RefreshRequestSerializer,
    RegisterSerializer,
    TokenPairSerializer,
    UserReadSerializer,
)


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return success_response(
            "User registered successfully.",
            UserReadSerializer(user).data,
            status_code=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        token_data = TokenPairSerializer.for_user(serializer.validated_data["user"])
        return success_response("Login successful.", token_data)


class RefreshTokenView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RefreshRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            refresh = RefreshToken(serializer.validated_data["refresh_token"])
            user = User.objects.get(id=refresh["user_id"], is_active=True)
        except (TokenError, KeyError, User.DoesNotExist):
            raise AuthenticationFailed("Invalid refresh token.")
        token_data = TokenPairSerializer.for_user(user)
        return success_response("Token refreshed successfully.", token_data)


class UserListView(generics.ListAPIView):
    serializer_class = UserReadSerializer
    permission_classes = [IsAdminRole]
    pagination_class = StandardPagination

    def get_queryset(self):
        queryset = User.objects.all().order_by("full_name")
        search = self.request.query_params.get("search")
        if search:
            queryset = queryset.filter(Q(full_name__icontains=search) | Q(email__icontains=search))
        return queryset

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return success_response("Users retrieved successfully.", serializer.data, self.paginator.get_meta())


class UserMeView(APIView):
    def get(self, request):
        return success_response("Current user retrieved successfully.", UserReadSerializer(request.user).data)
