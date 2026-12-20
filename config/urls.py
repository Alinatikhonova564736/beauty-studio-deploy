from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

from appointments import views as appointments_views


def healthz(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("healthz/", healthz),
    path("admin/", admin.site.urls),
    path("", appointments_views.dashboard, name="dashboard"),
    path("appointments/", include("appointments.urls")),
]