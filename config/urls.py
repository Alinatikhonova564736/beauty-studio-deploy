from django.contrib import admin
from django.urls import path, include
from django.views.generic.base import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', RedirectView.as_view(pattern_name='profile', permanent=False), name='home'),
    path("appointments/", include("appointments.urls")),  # <-- наш интерфейс
]