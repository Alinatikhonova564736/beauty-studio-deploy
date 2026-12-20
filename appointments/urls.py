from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"api/services", views.ServiceViewSet, basename="service")
router.register(r"api/masters", views.MasterViewSet, basename="master")
router.register(r"api/bookings", views.BookingViewSet, basename="booking")

urlpatterns = [
    path("", include(router.urls)),
]