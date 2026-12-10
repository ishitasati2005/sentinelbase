from __future__ import annotations

from django.db import models


class Department(models.Model):
    """Organisation unit. Users may be unassigned at first.

    We deactivate departments instead of deleting them. User.department
    uses on_delete=PROTECT, so a hard delete would fail while users remain
    linked — that is intentional.
    """

    name = models.CharField(max_length=150)
    code = models.SlugField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["code"], name="department_code_idx"),
            models.Index(fields=["is_active"], name="department_active_idx"),
        ]

    def __str__(self) -> str:
        return f"{self.code} — {self.name}"
