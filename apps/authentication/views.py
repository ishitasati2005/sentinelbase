from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .serializers import LoginSerializer, LogoutSerializer, UserProfileSerializer


class LoginView(TokenObtainPairView):
    """Authenticate an active user and return access/refresh JWTs."""

    permission_classes = (AllowAny,)
    serializer_class = LoginSerializer
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "auth_login"


class RefreshView(TokenRefreshView):
    """Exchange a valid refresh token for a new access token."""

    permission_classes = (AllowAny,)


class LogoutView(generics.GenericAPIView):
    """Revoke a refresh token. The refresh token itself authorizes logout."""

    permission_classes = (AllowAny,)
    serializer_class = LogoutSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


class MeView(generics.GenericAPIView):
    """Return the profile belonging to the authenticated access token."""

    permission_classes = (IsAuthenticated,)
    serializer_class = UserProfileSerializer

    def get(self, request, *args, **kwargs):
        return Response(self.get_serializer(request.user).data)
