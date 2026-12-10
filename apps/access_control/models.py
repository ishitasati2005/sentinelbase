from __future__ import annotations

from django.contrib.auth.models import Group
from django.db import models


class Role(models.Model):
    """Application role (Administrator / IT Technician / Viewer).

    Design choice
    -------------
    Django already has Groups + Permissions. Re-inventing a permission
    table would duplicate what `user.has_perm()` already does.

    We still need our own Role row because:
    - we want a stable `code` (ADMINISTRATOR, …)
    - we want `is_active` so a role can be turned off without deleting
      Django's Group
    - **User.role is the only assignment field** the product will honour

    The related Group stores *which Django permissions this role grants*.
    It is a permission catalogue, not a second assignment list. API
    checks go through `privileges.py` and ignore `user.groups`.
    """

    class Code(models.TextChoices):
        ADMINISTRATOR = "ADMINISTRATOR", "Administrator"
        IT_TECHNICIAN = "IT_TECHNICIAN", "IT Technician"
        VIEWER = "VIEWER", "Viewer"

    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    group = models.OneToOneField(
        Group,
        on_delete=models.PROTECT,
        related_name="application_role",
        help_text="Django Group that holds this role's permission set.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["code"], name="role_code_idx"),
            models.Index(fields=["is_active"], name="role_active_idx"),
        ]

    def __str__(self) -> str:
        status = "active" if self.is_active else "inactive"
        return f"{self.code} ({status})"
