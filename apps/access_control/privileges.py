"""Application-role checks.

Single source of truth
----------------------
A user is an Administrator / Technician / Viewer if and only if
`user.role` points at that Role **and** `role.is_active` is True.

We deliberately do *not* call `user.has_perm()` or inspect `user.groups`
here. Those can drift (someone added a Group in Django admin) or remain
after a role is deactivated. An inactive role must grant nothing.

Django `is_superuser` is also ignored. Superuser can still use Django
admin; it does not automatically become the IAM Administrator role.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from apps.access_control.models import Role

if TYPE_CHECKING:
    from apps.accounts.models import User


def assigned_role(user: User | None) -> Role | None:
    """Return the user's application role row, even if it is inactive.

    Anonymous / missing users have no role. This function does not
    interpret `is_active`; callers that grant access must use
    `active_assigned_role`.
    """

    if user is None or not getattr(user, "is_authenticated", False):
        return None
    return getattr(user, "role", None)


def active_assigned_role(user: User | None) -> Role | None:
    """Source of truth used for authorization: assigned *and* active."""

    role = assigned_role(user)
    if role is None or not role.is_active:
        return None
    return role


def role_grants_permission(user: User | None, permission: str) -> bool:
    """Return True if the user's *active* role's Group holds `permission`.

    `permission` uses Django's `"app_label.codename"` form, e.g.
    `"accounts.change_user"`.
    """

    role = active_assigned_role(user)
    if role is None:
        return False
    if "." not in permission:
        raise ValueError("Permission must look like 'app_label.codename'.")
    app_label, codename = permission.split(".", 1)
    return role.group.permissions.filter(
        content_type__app_label=app_label,
        codename=codename,
    ).exists()


def has_role_code(user: User | None, code: str) -> bool:
    """True only when the active assigned role matches `code`."""

    role = active_assigned_role(user)
    return role is not None and role.code == code


def is_administrator(user: User | None) -> bool:
    return has_role_code(user, Role.Code.ADMINISTRATOR)


def is_it_technician(user: User | None) -> bool:
    return has_role_code(user, Role.Code.IT_TECHNICIAN)


def is_viewer(user: User | None) -> bool:
    return has_role_code(user, Role.Code.VIEWER)
