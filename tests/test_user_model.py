from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError

User = get_user_model()


@pytest.mark.django_db
def test_create_user_hashes_password():
    user = User.objects.create_user(
        username="bob",
        email="bob@example.com",
        password="Str0ng-Pass-For-Tests",
    )
    assert user.password != "Str0ng-Pass-For-Tests"
    assert user.check_password("Str0ng-Pass-For-Tests")
    assert user.is_active is True
    assert user.is_staff is False
    assert user.is_superuser is False
    assert user.department_id is None
    assert user.role_id is None


@pytest.mark.django_db
def test_email_must_be_unique():
    User.objects.create_user(username="one", email="same@example.com", password="Str0ng-Pass-For-Tests")
    with pytest.raises(IntegrityError):
        User.objects.create_user(
            username="two",
            email="same@example.com",
            password="Str0ng-Pass-For-Tests",
        )


@pytest.mark.django_db
def test_username_must_be_unique():
    User.objects.create_user(username="same", email="a@example.com", password="Str0ng-Pass-For-Tests")
    with pytest.raises(IntegrityError):
        User.objects.create_user(
            username="same",
            email="b@example.com",
            password="Str0ng-Pass-For-Tests",
        )


@pytest.mark.django_db
def test_create_user_requires_email():
    with pytest.raises(ValueError, match="email"):
        User.objects.create_user(username="nobody", email="", password="Str0ng-Pass-For-Tests")


@pytest.mark.django_db
def test_auth_user_model_is_custom_user(settings):
    assert settings.AUTH_USER_MODEL == "accounts.User"
