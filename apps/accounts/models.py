from __future__ import annotations

from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.accounts.managers import UserManager


class User(AbstractUser):
    """Application user.

    Why a custom model from day one
    -------------------------------
    Django copies AUTH_USER_MODEL into every ForeignKey that points at a
    user (this app, django.contrib.admin.LogEntry, JWT outstanding tokens,
    later asset/ticket tables). If you start with auth.User and switch
    later, existing migrations still point at the old table. Teams usually
    have to dump/reload the database. We therefore set AUTH_USER_MODEL
    before the first `migrate`.

    Application role vs Django superuser
    ------------------------------------
    `is_superuser` / `is_staff` are Django's own flags (admin login,
    `createsuperuser`). They are NOT SentinelBase IAM roles. Privileged
    API actions must look at `user.role` through
    `apps.access_control.privileges` — and only if that role is active.
    """

    email = models.EmailField(unique=True)

    department = models.ForeignKey(
        "departments.Department",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="users",
        help_text="Optional org unit. PROTECT means we never silently delete a department that still has users.",
    )
    role = models.ForeignKey(
        "access_control.Role",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="users",
        help_text="Single source of truth for the application role. Do not use user.groups for this.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    REQUIRED_FIELDS = ["email"]

    class Meta(AbstractUser.Meta):
        ordering = ["username"]
        indexes = [
            models.Index(fields=["email"], name="user_email_idx"),
            models.Index(fields=["username"], name="user_username_idx"),
            models.Index(fields=["is_active"], name="user_is_active_idx"),
        ]

    def __str__(self) -> str:
        return self.username
