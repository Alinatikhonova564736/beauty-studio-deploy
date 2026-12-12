from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import dashboard, ServiceViewSet, MasterViewSet, BookingViewSet

router = DefaultRouter()
router.register("services", ServiceViewSet, basename="services")
router.register("masters", MasterViewSet, basename="masters")
router.register("bookings", BookingViewSet, basename="bookings")

urlpatterns = [
    path("", dashboard, name="dashboard"),
    path("api/", include(router.urls)),
]