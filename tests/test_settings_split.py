from __future__ import annotations

from pathlib import Path

import pytest
from django.core.exceptions import ImproperlyConfigured

from config.settings.security import ensure_production_safe


def test_development_and_production_files_are_separate():
    root = Path(__file__).resolve().parents[1] / "config" / "settings"
    assert (root / "development.py").is_file()
    assert (root / "production.py").is_file()
    assert (root / "test.py").is_file()
    assert (root / "base.py").is_file()


def test_production_rejects_debug():
    with pytest.raises(ImproperlyConfigured, match="must not run with DJANGO_DEBUG"):
        ensure_production_safe(debug=True, allowed_hosts=["example.com"])


def test_production_requires_allowed_hosts():
    with pytest.raises(ImproperlyConfigured, match="DJANGO_ALLOWED_HOSTS"):
        ensure_production_safe(debug=False, allowed_hosts=[])


def test_production_accepts_safe_values():
    ensure_production_safe(debug=False, allowed_hosts=["iam.example.com"])
