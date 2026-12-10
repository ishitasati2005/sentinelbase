from django.contrib import admin
from django.http import JsonResponse
from django.urls import path


def healthcheck(_request):
    """Tiny liveness endpoint so Docker/local setup can be verified.

    This is not an IAM feature. It returns no secrets and no user data.
    """

    return JsonResponse({"status": "ok", "service": "sentinelbase-iam"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", healthcheck, name="health"),
]
