"""Small production-safety checks, imported by production settings and tests."""

from __future__ import annotations

from django.core.exceptions import ImproperlyConfigured


def ensure_production_safe(*, debug: bool, allowed_hosts: list[str]) -> None:
    if debug:
        raise ImproperlyConfigured(
            "config.settings.production must not run with DJANGO_DEBUG=true."
        )
    if not allowed_hosts:
        raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS must be set in production.")
