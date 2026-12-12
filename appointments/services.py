from django.db import transaction
from django.utils import timezone
from .models import Booking, BookingEventLog, Master


class BookingServiceError(Exception):
    """Базовое исключение сервиса записей."""
    pass


class MasterNotAvailableError(BookingServiceError):
    """Мастер занят в выбранное время."""
    pass


class InvalidTransitionError(BookingServiceError):
    """Недопустимый переход статуса."""
    pass


def check_master_availability(master, appointment_date, exclude_booking_id=None):
    """
    Проверяет, свободен ли мастер в указанное время.
    Блокировка: ±60 минут от времени записи.
    """
    from datetime import timedelta
    start = appointment_date - timedelta(minutes=60)
    end = appointment_date + timedelta(minutes=60)

    qs = Booking.objects.filter(
        master=master,
        appointment_date__range=(start, end),
        status__in=[Booking.Status.ASSIGNED, Booking.Status.CONFIRMED]
    )
    if exclude_booking_id:
        qs = qs.exclude(id=exclude_booking_id)

    return not qs.exists()


def assign_master(booking, master, user):
    """
    Составная транзакция: назначить мастера + проверить расписание + залогировать.
    Использует пессимистическую блокировку select_for_update().
    """
    with transaction.atomic():
        # Пессимистическая блокировка строки мастера
        master = Master.objects.select_for_update().get(id=master.id)

        if not master.is_active:
            raise BookingServiceError("Мастер неактивен.")

        # Проверка доступности
        if not check_master_availability(master, booking.appointment_date, exclude_booking_id=booking.id):
            raise MasterNotAvailableError(
                f"Мастер {master.name} занят в это время."
            )

        old_status = booking.status
        booking.master = master
        booking.status = Booking.Status.ASSIGNED
        booking.save()

        # Логирование события
        BookingEventLog.objects.create(
            booking=booking,
            user=user,
            event_type=BookingEventLog.EventType.ASSIGN,
            old_status=old_status,
            new_status=booking.status,
            comment=f"Назначен мастер: {master.name}"
        )

        return booking


def confirm_booking(booking, user):
    """
    Подтвердить запись. Транзакция: смена статуса + логирование.
    """
    with transaction.atomic():
        Booking.objects.select_for_update().get(id=booking.id)

        old_status = booking.status
        booking.status = Booking.Status.CONFIRMED
        booking.save()

        BookingEventLog.objects.create(
            booking=booking,
            user=user,
            event_type=BookingEventLog.EventType.CONFIRM,
            old_status=old_status,
            new_status=booking.status,
            comment="Запись подтверждена клиентом"
        )

        return booking


def complete_booking(booking, user):
    """Завершить запись."""
    with transaction.atomic():
        Booking.objects.select_for_update().get(id=booking.id)

        old_status = booking.status
        booking.status = Booking.Status.COMPLETED
        booking.save()

        BookingEventLog.objects.create(
            booking=booking,
            user=user,
            event_type=BookingEventLog.EventType.COMPLETE,
            old_status=old_status,
            new_status=booking.status,
            comment="Услуга оказана"
        )

        return booking


def cancel_booking(booking, user, reason=""):
    """
    Отменить запись. Если мастер был назначен — освободить его.
    """
    with transaction.atomic():
        Booking.objects.select_for_update().get(id=booking.id)

        old_status = booking.status
        booking.status = Booking.Status.CANCELLED
        booking.save()

        BookingEventLog.objects.create(
            booking=booking,
            user=user,
            event_type=BookingEventLog.EventType.CANCEL,
            old_status=old_status,
            new_status=booking.status,
            comment=reason or "Запись отменена"
        )

        return booking


# Таблица допустимых переходов
ALLOWED_TRANSITIONS = {
    Booking.Status.PENDING: {Booking.Status.ASSIGNED, Booking.Status.CANCELLED},
    Booking.Status.ASSIGNED: {Booking.Status.CONFIRMED, Booking.Status.CANCELLED},
    Booking.Status.CONFIRMED: {Booking.Status.COMPLETED, Booking.Status.CANCELLED},
    Booking.Status.COMPLETED: set(),
    Booking.Status.CANCELLED: set(),
}


def validate_transition(old_status, new_status):
    """Проверка допустимости перехода статуса."""
    if new_status not in ALLOWED_TRANSITIONS.get(old_status, set()):
        raise InvalidTransitionError(
            f"Недопустимый переход: {old_status} → {new_status}"
        )