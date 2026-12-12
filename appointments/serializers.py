from django.utils import timezone
from rest_framework import serializers
from .models import Service, Master, Booking, BookingEventLog


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ("id", "name", "category", "duration_min", "price")


class MasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master
        fields = ("id", "name", "specialization", "rating", "is_active")


class BookingEventLogSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = BookingEventLog
        fields = ("id", "event_type", "old_status", "new_status",
                  "comment", "user_name", "created_at")


class BookingSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source="service.name", read_only=True)
    service_price = serializers.DecimalField(
        source="service.price", max_digits=8, decimal_places=2, read_only=True
    )
    master_name = serializers.CharField(source="master.name", read_only=True, default=None)
    events = BookingEventLogSerializer(many=True, read_only=True)

    class Meta:
        model = Booking
        fields = (
            "id", "service", "service_name", "service_price",
            "master", "master_name",
            "appointment_date", "status", "notes",
            "created_at", "updated_at", "events"
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_appointment_date(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError(
                "Дата и время записи должны быть в будущем."
            )
        return value

    def validate(self, attrs):
        if self.instance is None:
            if attrs.get("status", Booking.Status.PENDING) != Booking.Status.PENDING:
                raise serializers.ValidationError({
                    "status": "Новая запись должна иметь статус «Ожидает подтверждения»."
                })
            return attrs

        old_status = self.instance.status
        new_status = attrs.get("status", old_status)
        if new_status != old_status:
            from .services import validate_transition, InvalidTransitionError
            try:
                validate_transition(old_status, new_status)
            except InvalidTransitionError as e:
                raise serializers.ValidationError({"status": str(e)})
        return attrs