from __future__ import annotations

import pytest
from django.db.models.deletion import ProtectedError

from apps.accounts.models import User
from apps.departments.models import Department


@pytest.mark.django_db
def test_department_can_be_deactivated_without_dropping_users(department):
    user = User.objects.create_user(
        username="pat",
        email="pat@example.com",
        password="Str0ng-Pass-For-Tests",
        department=department,
    )
    department.is_active = False
    department.save(update_fields=["is_active"])
    user.refresh_from_db()
    assert user.department_id == department.id
    assert department.is_active is False


@pytest.mark.django_db
def test_department_hard_delete_is_blocked_while_users_exist(department):
    User.objects.create_user(
        username="pat",
        email="pat@example.com",
        password="Str0ng-Pass-For-Tests",
        department=department,
    )
    with pytest.raises(ProtectedError):
        department.delete()
