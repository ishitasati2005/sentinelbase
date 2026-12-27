from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    """Small, read-only representation of the authenticated account."""

    department = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "department",
            "role",
            "created_at",
        )
        read_only_fields = fields

    def get_department(self, user):
        if user.department_id is None:
            return None
        return {"id": user.department_id, "code": user.department.code, "name": user.department.name}

    def get_role(self, user):
        if user.role_id is None:
            return None
        return {
            "id": user.role_id,
            "code": user.role.code,
            "name": user.role.name,
            "is_active": user.role.is_active,
        }


class LoginSerializer(TokenObtainPairSerializer):
    """Issue a token pair and include the account profile in the response."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserProfileSerializer(self.user).data
        return data


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(write_only=True, trim_whitespace=True)

    def validate_refresh(self, value):
        try:
            return RefreshToken(value)
        except TokenError as exc:
            raise serializers.ValidationError("Invalid or expired refresh token.") from exc

    def save(self, **kwargs):
        refresh_token = self.validated_data["refresh"]
        try:
            refresh_token.blacklist()
        except TokenError as exc:
            raise serializers.ValidationError("Refresh token is invalid or already revoked.") from exc
        return refresh_token
