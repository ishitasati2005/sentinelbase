from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission

from apps.access_control.models import Role
from apps.departments.models import Department

User = get_user_model()


@pytest.fixture
def department(db) -> Department:
    return Department.objects.create(
        name="Information Technology",
        code="IT",
        description="IT operations",
    )


@pytest.fixture
def administrator_role(db) -> Role:
    return Role.objects.get(code=Role.Code.ADMINISTRATOR)


@pytest.fixture
def technician_role(db) -> Role:
    return Role.objects.get(code=Role.Code.IT_TECHNICIAN)


@pytest.fixture
def viewer_role(db) -> Role:
    return Role.objects.get(code=Role.Code.VIEWER)


def _make_user(**kwargs) -> User:
    defaults = {
        "username": "alice",
        "email": "alice@example.com",
        "password": "Str0ng-Pass-For-Tests",
        "first_name": "Alice",
        "last_name": "Example",
    }
    defaults.update(kwargs)
    password = defaults.pop("password")
    return User.objects.create_user(password=password, **defaults)


@pytest.fixture
def administrator_user(administrator_role, department) -> User:
    return _make_user(
        username="admin.user",
        email="admin.user@example.com",
        role=administrator_role,
        department=department,
    )


@pytest.fixture
def technician_user(technician_role, department) -> User:
    return _make_user(
        username="tech.user",
        email="tech.user@example.com",
        role=technician_role,
        department=department,
    )


@pytest.fixture
def viewer_user(viewer_role, department) -> User:
    return _make_user(
        username="viewer.user",
        email="viewer.user@example.com",
        role=viewer_role,
        department=department,
    )


@pytest.fixture
def superuser_without_role(db) -> User:
    """Django superuser is NOT an application Administrator."""

    return User.objects.create_superuser(
        username="root",
        email="root@example.com",
        password="Str0ng-Pass-For-Tests",
    )


@pytest.fixture
def extra_group_with_user_change(db) -> Group:
    group = Group.objects.create(name="rogue-admin-group")
    perm = Permission.objects.get(content_type__app_label="accounts", codename="change_user")
    group.permissions.add(perm)
    return group
