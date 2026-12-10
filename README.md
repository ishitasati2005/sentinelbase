# SentinelBase — Identity & Access Management (Module 1)

SentinelBase is an **independent learning project**: a Django backend that will grow into an enterprise-style IT operations platform (assets, tickets, departments, audit). This repository currently implements **Stage 2 — Foundation** of the IAM module.

It is **not affiliated with, deployed at, or used by any real defence or government organisation**. Workflows are inspired by common enterprise IT administration patterns, not by any employer’s internal systems.

## What Stage 2 includes

- Django project with **separate development, production, and test settings**
- PostgreSQL as the only application database (SQLite is not used)
- Custom `User` model **before** the first migration
- `Department` and `Role` models
- Three seeded application roles: Administrator, IT Technician, Viewer
- Privilege helper that treats **`User.role` as the only assignment**, and **ignores inactive roles**
- Docker Compose for local development
- Automated tests for the user model and inactive-role behaviour

Authentication endpoints (JWT login, refresh, logout) land in **Stage 3**. Do not expect `/api/v1/` to exist yet.

## Why the custom user model exists on day one

Django stores `AUTH_USER_MODEL` inside every foreign key that points at a user (`admin.LogEntry`, sessions, later JWT token tables, future asset assignments). If you migrate once with `auth.User` and change later, old migrations still point at the old table. The usual “fix” is a new database. We set `AUTH_USER_MODEL = "accounts.User"` before the first `migrate`.

## Application roles vs Django superuser

| Concept | Meaning in this project |
| --- | --- |
| `is_superuser` / `is_staff` | Django machinery (admin site, `createsuperuser`) |
| `User.role` | **Single source of truth** for Administrator / IT Technician / Viewer |
| `Role.group` | Catalogue of Django permissions that role *would* grant **when active** |
| `user.groups` | **Not** used for IAM authorization |

`apps.access_control.privileges` never calls `user.has_perm()` and never treats `is_superuser` as Administrator. An **inactive** role grants **no** privileged access, even if the user is still linked to it and even if they were added to extra Groups.

Deactivating a department or role does not delete rows. `User.department` and `User.role` use `on_delete=PROTECT` so a hard delete fails while people are still assigned.

## Technology versions (Stage 2)

| Package | Version |
| --- | --- |
| Python | 3.12 in Docker; 3.13 is fine locally |
| Django | 5.2.7 (LTS) |
| Django REST Framework | 3.16.1 |
| Simple JWT | 5.5.1 (used from Stage 3) |
| django-filter | 25.1 |
| drf-spectacular | 0.28.0 |
| psycopg | 3.2.10 |
| pytest / pytest-django | 8.4.2 / 4.11.1 |
| PostgreSQL | 16 (Compose image) |

## Local setup

### 1. Copy environment variables

```powershell
cd C:\Users\HP\Documents\sentinelbase
copy .env.example .env
```

Edit `.env` and set `DJANGO_SECRET_KEY` and `POSTGRES_PASSWORD` to your own values (they can be long random strings for classwork).

### 2. Database

**Option A — Docker Compose** (application + PostgreSQL):

```powershell
docker compose up --build
```

Then open `http://127.0.0.1:8000/health/` (should return `{"status":"ok",...}`) and `http://127.0.0.1:8000/admin/`.

**Option B — PostgreSQL on the host**, Python venv for Django:

Create a database matching `.env` (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`). Then:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

`createsuperuser` makes a Django superuser. That is **not** the Administrator application role. After Stage 4 you will assign `User.role`. For now you can attach it in the Django admin (`Role` list, then edit the user).

### 3. Tests

PostgreSQL must be running. Tests use database `sentinelbase_test` by default (see `config/settings/test.py`). Create that database once, or let the same role create it:

```sql
CREATE DATABASE sentinelbase_test;
```

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

### First administrator (Stage 2)

```powershell
python manage.py createsuperuser
python manage.py runserver
```

In Django admin, set the user’s **Role** to `ADMINISTRATOR`. Until Stage 3 there is no JWT login.

## Project layout

```
config/                 # Django project (settings, URLs, WSGI)
  settings/
    base.py             # Shared
    development.py      # Local DEBUG allowed
    production.py       # DEBUG forbidden; TLS-oriented cookie flags
    test.py             # Pytest
apps/
  accounts/             # Custom User
  departments/          # Department
  access_control/       # Role + privilege helper + seed migration
  audit/                # Placeholder until Stage 5
tests/
```

## ER diagram (foundation)

```mermaid
erDiagram
    User ||--o| Department : "assigned to"
    User ||--o| Role : "application role (source of truth)"
    Role ||--|| Group : "permission catalogue"
    Group ||--o{ Permission : "grants when role is active"

    User {
        string username UK
        string email UK
        bool is_active
        bool is_staff
        bool is_superuser
        int department_id FK
        int role_id FK
    }
    Department {
        string code UK
        bool is_active
    }
    Role {
        string code UK
        bool is_active
        int group_id FK
    }
```

## Security limitations (honest)

- No API authentication yet (Stage 3).
- Django admin is a privileged UI; protect it. It does not replace future API permission classes.
- Privilege helper is used by tests; views are not wired to it until Stage 4.
- Audit logging is not implemented (Stage 5).
- API throttling is not implemented; even later, throttling is **not** a complete brute-force defence.
- `docker-compose.yml` publishes PostgreSQL to localhost for developer convenience. `docker-compose.production.yml` removes that port mapping. Neither file is a full production deployment.

## Licence / status

Learning project, Module 1, Stage 2. Not production-ready.
