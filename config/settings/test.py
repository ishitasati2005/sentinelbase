"""Pytest settings.

Uses PostgreSQL like every other environment. SQLite is not used.
Privileges tests run against the same Role/User models as development.
"""

from __future__ import annotations

import os

# Set test defaults *before* importing base.py so a missing .env still boots.
os.environ.setdefault("DJANGO_SECRET_KEY", "sentinelbase-test-secret-not-for-production")
os.environ.setdefault("POSTGRES_DB", "sentinelbase")
os.environ.setdefault("POSTGRES_USER", "sentinelbase")
os.environ.setdefault("POSTGRES_PASSWORD", "sentinelbase")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_PORT", "5432")

from .base import *  # noqa: E402, F403
from .base import env_list  # noqa: E402

DEBUG = False
SECRET_KEY = "sentinelbase-test-secret-not-for-production"

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", default="localhost,testserver")

# Django opens POSTGRES_DB, then creates this dedicated test database.
DATABASES["default"]["TEST"] = {  # noqa: F405
    "NAME": os.environ.get("POSTGRES_TEST_DB", "sentinelbase_test"),
}

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    }
}
