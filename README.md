# SentinelBase — Identity & Access Management

SentinelBase is an independent learning project: a Django backend that will grow into an enterprise-style IT operations platform (assets, tickets, departments, audit). It is not affiliated with, deployed at, or used by any real defence or government organisation.

## Current implementation

- Separate development, production, and test settings; PostgreSQL only.
- Custom User model, Department and Role models.
- Administrator, IT Technician and Viewer seeded roles.
- JWT authentication with login, refresh, logout and current-user endpoints.
- Refresh-token rotation and blacklist-based revocation.
- Login endpoint throttling (5 attempts per minute per client IP by default).
- Automated tests for user model, role privileges and authentication.

## Authentication API

All endpoints are prefixed with `/api/v1/auth/`.

| Method | Endpoint | Purpose | Authentication |
| --- | --- | --- | --- |
| POST | `login/` | Username/password; returns access and refresh tokens plus profile | Public |
| POST | `refresh/` | Exchange refresh token for a new access token (and rotated refresh token) | Public |
| POST | `logout/` | Blacklist the supplied refresh token | Refresh token in request body |
| GET | `me/` | Return the authenticated user's profile | Bearer access token |

Example login request:

```json
{
  "username": "admin.user",
  "password": "your-password"
}
```

Use the returned access token on protected requests:

```
Authorization: Bearer <access-token>
```

Logout request:

```json
{
  "refresh": "<refresh-token>"
}
```

Access tokens expire after 15 minutes. Refresh tokens expire after one day and are rotated on refresh; the previous refresh token is blacklisted. Logout revokes the submitted refresh token. A user profile includes identity, department and assigned role metadata; it does not expose credentials or token contents.

## Authentication is not authorization

A valid JWT proves which user is making a request. It does not grant an IAM role or decide which resources that user may access. Role-based API permission classes and department-scoped access are separate follow-up work. The project continues to treat `User.role` as the only application-role assignment source; Django superuser status and arbitrary Group membership do not silently become an application Administrator role.

## Role and permission model

SentinelBase separates its application-level `Role` from Django's built-in `Group` and `Permission` models:

- `User.role` is a foreign key to one SentinelBase `Role`, making it the source of the user's application-role assignment.
- Each SentinelBase `Role` has a one-to-one link to a Django `Group`.
- The linked `Group` stores the Django permissions granted by that role. A permission represents an action such as adding, changing, deleting or viewing a model.
- Arbitrary membership in `User.groups` is not treated as an application-role assignment.

This keeps business role metadata (such as a stable role code and active/inactive status) separate from Django's permission catalogue. The role and permission helper functions provide the current foundation; complete enforcement across API endpoints is still planned work.

## Local setup

1. Copy `.env.example` to `.env` and configure the Django secret and PostgreSQL credentials.
2. Start PostgreSQL (or use Docker Compose).
3. Install dependencies with `pip install -r requirements.txt`.
4. Apply migrations, including SimpleJWT blacklist tables:

```bash
python manage.py migrate
python manage.py runserver
```

The health endpoint is `http://127.0.0.1:8000/health/`.

Run tests with PostgreSQL running and the test database configured:

```bash
pytest
```

## Security notes

- Keep `DJANGO_SECRET_KEY` private and use a strong unique value outside tests.
- Use HTTPS in deployed environments; bearer tokens must not travel over plaintext HTTP.
- Logout revokes refresh tokens, not already-issued access tokens. Their remaining lifetime is limited to 15 minutes.
- Login throttling is a best-effort abuse control, not a complete brute-force defence. Multi-worker deployments should configure a shared cache (such as Redis); account lockout policy and MFA are not implemented.
- Do not treat Django admin access as a substitute for API authorization.

## Project layout

```
config/                 # Django project settings and URLs
apps/
  accounts/             # Custom User
  departments/          # Department
  access_control/       # Role and privilege helpers
  authentication/       # JWT API endpoints and serializers
  audit/                # Placeholder for audit logging
tests/                  # Automated tests
```
