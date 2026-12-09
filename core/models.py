# Импортируем настройки проекта (для получения модели User)
from django.conf import settings
# Импортируем модуль моделей Django
from django.db import models

# Абстрактная базовая модель. От нее будут наследоваться все остальные таблицы.
# Она добавляет поля created_at и updated_at во все таблицы.
class TimeStampedModel(models.Model):
    # Дата и время создания записи (заполняется автоматически при создании)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    # Дата и время последнего обновления (обновляется автоматически при каждом save)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)
    
    class Meta:
        # abstract = True означает, что эта модель не создаст таблицу в БД,
        # а будет использоваться только как родитель для других моделей
        abstract = True

# Таблица 1: Категории (типы) номеров (например, "Стандарт", "Люкс")
class RoomType(TimeStampedModel):
    name = models.CharField("Название", max_length=100, unique=True)
    base_price = models.DecimalField("Базовая цена", max_digits=10, decimal_places=2)
    capacity = models.PositiveSmallIntegerField("Вместимость", default=2)
    
    # Строковое представление объекта (возвращает название категории)
    def __str__(self): 
        return self.name

# Таблица 2: Конкретные номера в отеле
class Room(TimeStampedModel):
    number = models.CharField("Номер", max_length=10, unique=True)
    # Связь с таблицей RoomType (один ко многим). PROTECT запрещает удалять категорию, если есть номера.
    room_type = models.ForeignKey(RoomType, on_delete=models.PROTECT, related_name="rooms")
    floor = models.PositiveSmallIntegerField("Этаж")
    # Поле для загрузки фото (сохраняется в папку media/rooms/)
    image = models.ImageField("Фото", upload_to="rooms/", blank=True, null=True)
    is_active = models.BooleanField("Доступен", default=True)
    
    def __str__(self): 
        return f"№{self.number}"

# Таблица 3: Бронирования
class Booking(TimeStampedModel):
    # Связь с таблицей пользователей (кто забронировал)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    # Связь с таблицей номеров (какой номер забронирован)
    room = models.ForeignKey(Room, on_delete=models.PROTECT)
    check_in = models.DateField("Заезд")
    check_out = models.DateField("Выезд")
    status = models.CharField(max_length=20, default="confirmed")
    total_price = models.DecimalField("Итого", max_digits=10, decimal_places=2, default=0)
    
    def __str__(self): 
        return f"Бронь {self.user} - {self.room}"

# Таблица 4: Отзывы
class Review(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name="reviews")
    text = models.TextField("Текст")
    # Связь многие ко многим для лайков (пользователь может лайкнуть много отзывов, отзыв может иметь много лайков)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="liked_reviews", blank=True)
    
    def __str__(self): 
        return f"Отзыв от {self.user}"