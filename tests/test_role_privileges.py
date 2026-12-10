"""Inactive roles must not grant privileged access.

These tests lock the Stage 1 decision: User.role is the only assignment
we honour. Django Groups and is_superuser cannot smuggle privileges
through apps.access_control.privileges.
"""

from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser

from apps.access_control.models import Role
from apps.access_control.privileges import (
    active_assigned_role,
    is_administrator,
    is_it_technician,
    is_viewer,
    role_grants_permission,
)

User = get_user_model()

CHANGE_USER = "accounts.change_user"
VIEW_USER = "accounts.view_user"
VIEW_DEPARTMENT = "departments.view_department"


@pytest.mark.django_db
def test_seeded_roles_exist():
    codes = set(Role.objects.values_list("code", flat=True))
    assert codes == {
        Role.Code.ADMINISTRATOR,
        Role.Code.IT_TECHNICIAN,
        Role.Code.VIEWER,
    }


@pytest.mark.django_db
def test_active_administrator_has_privileged_permissions(administrator_user):
    assert is_administrator(administrator_user)
    assert role_grants_permission(administrator_user, CHANGE_USER)
    assert role_grants_permission(administrator_user, VIEW_USER)


@pytest.mark.django_db
def test_technician_cannot_change_users(technician_user):
    assert is_it_technician(technician_user)
    assert role_grants_permission(technician_user, VIEW_USER)
    assert role_grants_permission(technician_user, CHANGE_USER) is False
    assert is_administrator(technician_user) is False


@pytest.mark.django_db
def test_viewer_cannot_view_users(viewer_user):
    assert is_viewer(viewer_user)
    assert role_grants_permission(viewer_user, VIEW_DEPARTMENT)
    assert role_grants_permission(viewer_user, VIEW_USER) is False
    assert role_grants_permission(viewer_user, CHANGE_USER) is False


@pytest.mark.django_db
def test_inactive_administrator_role_grants_nothing(administrator_user, administrator_role):
    assert role_grants_permission(administrator_user, CHANGE_USER)

    administrator_role.is_active = False
    administrator_role.save(update_fields=["is_active"])
    administrator_user.refresh_from_db()

    assert administrator_user.role_id == administrator_role.id
    assert active_assigned_role(administrator_user) is None
    assert is_administrator(administrator_user) is False
    assert role_grants_permission(administrator_user, CHANGE_USER) is False
    assert role_grants_permission(administrator_user, VIEW_USER) is False


@pytest.mark.django_db
def test_inactive_technician_role_grants_nothing(technician_user, technician_role):
    technician_role.is_active = False
    technician_role.save(update_fields=["is_active"])
    technician_user.refresh_from_db()

    assert is_it_technician(technician_user) is False
    assert role_grants_permission(technician_user, VIEW_USER) is False


@pytest.mark.django_db
def test_groups_are_not_a_second_source_of_truth(
    viewer_user, extra_group_with_user_change
):
    viewer_user.groups.add(extra_group_with_user_change)
    # Django's built-in check would see the group; our helper must not.
    assert viewer_user.has_perm(CHANGE_USER)
    assert role_grants_permission(viewer_user, CHANGE_USER) is False


@pytest.mark.django_db
def test_superuser_without_application_role_is_not_administrator(superuser_without_role):
    assert superuser_without_role.is_superuser is True
    assert superuser_without_role.role_id is None
    assert is_administrator(superuser_without_role) is False
    assert role_grants_permission(superuser_without_role, CHANGE_USER) is False


@pytest.mark.django_db
def test_unassigned_user_has_no_privileges(db):
    user = User.objects.create_user(
        username="plain",
        email="plain@example.com",
        password="Str0ng-Pass-For-Tests",
    )
    assert active_assigned_role(user) is None
    assert role_grants_permission(user, VIEW_DEPARTMENT) is False


def test_anonymous_user_has_no_privileges():
    anon = AnonymousUser()
    assert active_assigned_role(anon) is None
    assert role_grants_permission(anon, CHANGE_USER) is False
