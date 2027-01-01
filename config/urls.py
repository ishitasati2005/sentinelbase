from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def healthcheck(_request):
    """Tiny liveness endpoint so Docker/local setup can be verified."""
    return JsonResponse({"status": "ok", "service": "sentinelbase-iam"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", healthcheck, name="health"),
    path("api/v1/auth/", include("apps.authentication.urls")),
]
