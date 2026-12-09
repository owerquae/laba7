from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q  # Импортируем Q для сложных условий поиска (ИЛИ)
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView
from .forms import RegisterForm, BookingForm, ReviewForm
from .models import Room, Booking

# Отображение списка всех доступных номеров с поиском (доступно гостям)
class RoomListView(ListView):
    model = Room
    template_name = "core/room_list.html"
    context_object_name = "rooms"
    
    def get_queryset(self): 
        # Берем только активные номера и подтягиваем категорию одним запросом
        qs = Room.objects.filter(is_active=True).select_related("room_type")
        
        # Получаем поисковый запрос из URL (например, /?q=Люкс)
        query = self.request.GET.get("q")
        
        if query:
            # Ищем совпадения по номеру комнаты ИЛИ по названию категории (icontains — без учета регистра)
            qs = qs.filter(Q(number__icontains=query) | Q(room_type__name__icontains=query))
            
        return qs
    
    # Передаем поисковый запрос обратно в шаблон, чтобы он остался в строке поиска
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "")
        return ctx

# Детальная страница номера: фото, описание, форма брони и отзывы
def room_detail(request, pk):
    room = get_object_or_404(Room, pk=pk)
    return render(request, "core/room_detail.html", {
        "room": room, 
        "reviews": room.reviews.all(),
        "booking_form": BookingForm(), 
        "review_form": ReviewForm(),
    })

# Обработка формы бронирования (только для авторизованных)
@login_required
def book_room(request, pk):
    room = get_object_or_404(Room, pk=pk)
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            # Сохраняем бронь, но пока не фиксируем в БД (commit=False), чтобы добавить юзера и номер
            b = form.save(commit=False)
            b.user = request.user
            b.room = room
            b.total_price = 1000 # Заглушка для теста
            b.save()
            messages.success(request, "Забронировано!")
            return redirect("room_list")
    return redirect("room_detail", pk=pk)

# Обработка добавления отзыва (только для авторизованных)
@login_required
def add_review(request, pk):
    room = get_object_or_404(Room, pk=pk)
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            rev = form.save(commit=False)
            rev.user = request.user
            rev.room = room
            rev.save()
    return redirect("room_detail", pk=pk)

# Регистрация нового пользователя
def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            # Сразу авторизовываем пользователя после успешной регистрации
            login(request, form.save())
            return redirect("room_list")
    else: 
        form = RegisterForm()
    return render(request, "core/register.html", {"form": form})