from django.contrib import admin
from .models import Service, Master, Booking, BookingEventLog


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "category", "duration_min", "price")
    list_filter = ("category",)
    search_fields = ("name",)


@admin.register(Master)
class MasterAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "specialization", "rating", "is_active")
    list_filter = ("specialization", "is_active")
    search_fields = ("name",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "client", "service", "master", "appointment_date", "status")
    list_filter = ("status", "service", "master")
    search_fields = ("client__username", "notes")
    readonly_fields = ("created_at", "updated_at")


@admin.register(BookingEventLog)
class BookingEventLogAdmin(admin.ModelAdmin):
    list_display = ("id", "booking", "event_type", "user", "created_at")
    list_filter = ("event_type",)
    readonly_fields = ("created_at",)