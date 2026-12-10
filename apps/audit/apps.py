from django.apps import AppConfig


class AuditConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.audit"
    label = "audit"
    verbose_name = "Audit"


# Stage 5 will add AuditLog. The app exists now so INSTALLED_APPS stays stable.
