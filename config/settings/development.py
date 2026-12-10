"""Local development settings.

DEBUG is allowed here. Do not copy these defaults into production.py.
"""

from __future__ import annotations

from .base import *  # noqa: F403
from .base import env, env_bool, env_list

SECRET_KEY = env("DJANGO_SECRET_KEY")
DEBUG = env_bool("DJANGO_DEBUG", default=True)

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", default="localhost,127.0.0.1")

# Convenient for `manage.py runserver`. Production must not inherit this.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Show SQL in the console only if you opt in — keeps beginner logs readable.
if env_bool("DJANGO_SQL_ECHO", default=False):
    LOGGING = {
        "version": 1,
        "disable_existing_loggers": False,
        "handlers": {"console": {"class": "logging.StreamHandler"}},
        "loggers": {
            "django.db.backends": {"handlers": ["console"], "level": "DEBUG"},
        },
    }
