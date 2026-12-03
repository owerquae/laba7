from django.db import models
from django.contrib.auth.models import User

class Room(models.Model):
    """Модель Номера (таблица 1)"""
    number = models.CharField(max_length=10, unique=True, verbose_name="Номер комнаты")
    category = models.CharField(max_length=50, verbose_name="Категория (Люкс, Стандарт и т.д.)")
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена за ночь")
    capacity = models.IntegerField(verbose_name="Вместимость (чел.)")
    is_available = models.BooleanField(default=True, verbose_name="Доступен для брони")

    class Meta:
        verbose_name = "Номер"
        verbose_name_plural = "Номера"

    def __str__(self):
        return f"{self.category} - №{self.number}"


class Guest(models.Model):
    """Модель Гостя (таблица 2)"""
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    email = models.EmailField(unique=True, verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Телефон")
    # Связь с пользователем Django (опционально, для интеграции с JWT)
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = "Гость"
        verbose_name_plural = "Гости"

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Booking(models.Model):
    """Модель Бронирования (таблица 3, связывает Номер и Гостя)"""
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings', verbose_name="Номер")
    guest = models.ForeignKey(Guest, on_delete=models.CASCADE, related_name='bookings', verbose_name="Гость")
    check_in = models.DateField(verbose_name="Дата заезда")
    check_out = models.DateField(verbose_name="Дата выезда")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    status = models.CharField(
        max_length=20, 
        default='confirmed', 
        choices=[('confirmed', 'Подтверждено'), ('cancelled', 'Отменено'), ('checked_in', 'Заселен')],
        verbose_name="Статус"
    )

    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"

    def __str__(self):
        return f"Бронь №{self.id} - {self.guest} (Номер {self.room.number})"