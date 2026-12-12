from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Service, Master, Booking, BookingEventLog
from .serializers import ServiceSerializer, MasterSerializer, BookingSerializer
from .services import (
    assign_master, confirm_booking, complete_booking, cancel_booking,
    validate_transition, MasterNotAvailableError, InvalidTransitionError,
    BookingServiceError
)


@login_required(login_url="/admin/login/")
@ensure_csrf_cookie
def dashboard(request):
    return render(request, "appointments/dashboard.html")


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Service.objects.all().order_by("category", "name")
    serializer_class = ServiceSerializer
    permission_classes = [IsAuthenticated]


class MasterViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Master.objects.filter(is_active=True).order_by("name")
    serializer_class = MasterSerializer
    permission_classes = [IsAuthenticated]


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Booking.objects.filter(
            client=self.request.user
        ).select_related("service", "master").prefetch_related("events")

        status_filter = self.request.query_params.get("status")
        master_filter = self.request.query_params.get("master")

        if status_filter:
            qs = qs.filter(status=status_filter)
        if master_filter:
            qs = qs.filter(master_id=master_filter)

        return qs.order_by("-appointment_date")

    def perform_create(self, serializer):
        booking = serializer.save(client=self.request.user)
        BookingEventLog.objects.create(
            booking=booking,
            user=self.request.user,
            event_type=BookingEventLog.EventType.CREATE,
            old_status="",
            new_status=booking.status,
            comment="Запись создана"
        )

    @action(detail=True, methods=["post"], url_path="assign")
    def assign(self, request, pk=None):
        booking = self.get_object()
        master_id = request.data.get("master")
        if not master_id:
            return Response({"error": "Не указан мастер"}, status=400)

        try:
            master = Master.objects.get(id=master_id)
            updated = assign_master(booking, master, request.user)
            return Response(self.get_serializer(updated).data)
        except Master.DoesNotExist:
            return Response({"error": "Мастер не найден"}, status=404)
        except MasterNotAvailableError as e:
            return Response({"error": str(e)}, status=400)
        except BookingServiceError as e:
            return Response({"error": str(e)}, status=400)

    @action(detail=True, methods=["post"], url_path="confirm")
    def confirm(self, request, pk=None):
        booking = self.get_object()
        try:
            updated = confirm_booking(booking, request.user)
            return Response(self.get_serializer(updated).data)
        except InvalidTransitionError as e:
            return Response({"error": str(e)}, status=400)

    @action(detail=True, methods=["post"], url_path="complete")
    def complete(self, request, pk=None):
        booking = self.get_object()
        try:
            updated = complete_booking(booking, request.user)
            return Response(self.get_serializer(updated).data)
        except InvalidTransitionError as e:
            return Response({"error": str(e)}, status=400)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        booking = self.get_object()
        reason = request.data.get("reason", "")
        try:
            updated = cancel_booking(booking, request.user, reason)
            return Response(self.get_serializer(updated).data)
        except InvalidTransitionError as e:
            return Response({"error": str(e)}, status=400)