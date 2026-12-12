from django.db import models
from django.conf import settings


class Service(models.Model):
    """Справочник бьюти-услуг."""

    class Category(models.TextChoices):
        HAIR = "hair", "Волосы"
        NAILS = "nails", "Ногти"
        FACE = "face", "Лицо"
        BODY = "body", "Тело"

    name = models.CharField(max_length=100, unique=True, verbose_name="Название услуги")
    category = models.CharField(
        max_length=10,
        choices=Category.choices,
        verbose_name="Категория"
    )
    duration_min = models.PositiveIntegerField(
        help_text="Длительность в минутах",
        verbose_name="Длительность (мин)"
    )
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name="Цена (₽)"
    )

    class Meta:
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"
        ordering = ["category", "name"]

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class Master(models.Model):
    """Справочник мастеров бьюти-студии."""

    class Specialization(models.TextChoices):
        HAIR = "hair", "Волосы"
        NAILS = "nails", "Ногти"
        FACE = "face", "Лицо"
        BODY = "body", "Тело"

    name = models.CharField(max_length=100, verbose_name="Имя мастера")
    specialization = models.CharField(
        max_length=10,
        choices=Specialization.choices,
        verbose_name="Специализация"
    )
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=5.00,
        verbose_name="Рейтинг"
    )
    is_active = models.BooleanField(default=True, verbose_name="Активен")

    class Meta:
        verbose_name = "Мастер"
        verbose_name_plural = "Мастера"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_specialization_display()})"


class Booking(models.Model):
    """Запись клиента на услугу."""

    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает подтверждения"
        ASSIGNED = "assigned", "Мастер назначен"
        CONFIRMED = "confirmed", "Подтверждена"
        COMPLETED = "completed", "Завершена"
        CANCELLED = "cancelled", "Отменена"

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
        verbose_name="Клиент"
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="bookings",
        verbose_name="Услуга"
    )
    master = models.ForeignKey(
        Master,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="bookings",
        verbose_name="Мастер"
    )
    appointment_date = models.DateTimeField(verbose_name="Дата и время записи")
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="Статус"
    )
    notes = models.TextField(blank=True, verbose_name="Комментарий клиента")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создано")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлено")

    class Meta:
        verbose_name = "Запись"
        verbose_name_plural = "Записи"
        ordering = ["-appointment_date"]

    def __str__(self):
        return f"{self.client} → {self.service.name} ({self.appointment_date:%d.%m.%Y %H:%M})"


class BookingEventLog(models.Model):
    """Журнал событий записей (аудит-лог)."""

    class EventType(models.TextChoices):
        CREATE = "create", "Создана"
        ASSIGN = "assign", "Назначен мастер"
        CONFIRM = "confirm", "Подтверждена"
        COMPLETE = "complete", "Завершена"
        CANCEL = "cancel", "Отменена"
        REJECT = "reject", "Отклонена сервером"

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name="events",
        verbose_name="Запись"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        verbose_name="Инициатор"
    )
    event_type = models.CharField(
        max_length=10,
        choices=EventType.choices,
        verbose_name="Тип события"
    )
    old_status = models.CharField(
        max_length=10,
        blank=True,
        verbose_name="Старый статус"
    )
    new_status = models.CharField(
        max_length=10,
        blank=True,
        verbose_name="Новый статус"
    )
    comment = models.TextField(blank=True, verbose_name="Комментарий")
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Время события"
    )

    class Meta:
        verbose_name = "Событие записи"
        verbose_name_plural = "Журнал событий"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.booking} — {self.get_event_type_display()} ({self.created_at:%d.%m.%Y %H:%M})"