from __future__ import annotations

import pytest
from django.core.cache import cache
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_login_returns_tokens_and_profile(api_client, administrator_user):
    response = api_client.post(
        reverse("authentication:login"),
        {"username": administrator_user.username, "password": "Str0ng-Pass-For-Tests"},
        format="json",
    )

    assert response.status_code == 200
    assert response.data["access"]
    assert response.data["refresh"]
    assert response.data["user"]["id"] == administrator_user.id
    assert response.data["user"]["role"]["code"] == "ADMINISTRATOR"


@pytest.mark.django_db
def test_login_rejects_incorrect_password(api_client, administrator_user):
    response = api_client.post(
        reverse("authentication:login"),
        {"username": administrator_user.username, "password": "incorrect"},
        format="json",
    )
    assert response.status_code == 401


@pytest.mark.django_db
def test_login_rejects_inactive_user(api_client, administrator_user):
    administrator_user.is_active = False
    administrator_user.save(update_fields=["is_active"])

    response = api_client.post(
        reverse("authentication:login"),
        {"username": administrator_user.username, "password": "Str0ng-Pass-For-Tests"},
        format="json",
    )
    assert response.status_code == 401


@pytest.mark.django_db
def test_me_requires_authentication(api_client):
    response = api_client.get(reverse("authentication:me"))
    assert response.status_code == 401


@pytest.mark.django_db
def test_me_returns_authenticated_profile(api_client, technician_user):
    login = api_client.post(
        reverse("authentication:login"),
        {"username": technician_user.username, "password": "Str0ng-Pass-For-Tests"},
        format="json",
    )
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")

    response = api_client.get(reverse("authentication:me"))
    assert response.status_code == 200
    assert response.data["username"] == technician_user.username
    assert response.data["role"]["code"] == "IT_TECHNICIAN"


@pytest.mark.django_db
def test_refresh_returns_new_access_token(api_client, viewer_user):
    login = api_client.post(
        reverse("authentication:login"),
        {"username": viewer_user.username, "password": "Str0ng-Pass-For-Tests"},
        format="json",
    )

    response = api_client.post(
        reverse("authentication:refresh"), {"refresh": login.data["refresh"]}, format="json"
    )
    assert response.status_code == 200
    assert response.data["access"]


@pytest.mark.django_db
def test_logout_blacklists_refresh_token(api_client, administrator_user):
    login = api_client.post(
        reverse("authentication:login"),
        {"username": administrator_user.username, "password": "Str0ng-Pass-For-Tests"},
        format="json",
    )
    refresh = login.data["refresh"]

    logout = api_client.post(
        reverse("authentication:logout"), {"refresh": refresh}, format="json"
    )
    assert logout.status_code == 200

    refresh_again = api_client.post(
        reverse("authentication:refresh"), {"refresh": refresh}, format="json"
    )
    assert refresh_again.status_code == 401


@pytest.mark.django_db
def test_logout_rejects_malformed_refresh_token(api_client):
    response = api_client.post(
        reverse("authentication:logout"), {"refresh": "not-a-jwt"}, format="json"
    )
    assert response.status_code == 400



@pytest.mark.django_db
@override_settings(REST_FRAMEWORK={"DEFAULT_THROTTLE_RATES": {"auth_login": "2/min"}})
def test_login_is_rate_limited(api_client, administrator_user):
    cache.clear()
    payload = {
        "username": administrator_user.username,
        "password": "Str0ng-Pass-For-Tests",
    }

    first = api_client.post(reverse("authentication:login"), payload, format="json")
    second = api_client.post(reverse("authentication:login"), payload, format="json")
    third = api_client.post(reverse("authentication:login"), payload, format="json")

    assert first.status_code == 200
    assert second.status_code == 200
    assert third.status_code == 429
    cache.clear()
