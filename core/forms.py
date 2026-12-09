from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Booking, Review

# Форма для регистрации нового пользователя
class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

# Форма для оформления бронирования (даты заезда и выезда)
class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("check_in", "check_out")
        widgets = {
            # Используем HTML5 виджет календаря для удобного выбора дат
            "check_in": forms.DateInput(attrs={"type": "date"}),
            "check_out": forms.DateInput(attrs={"type": "date"}),
        }

# Форма для добавления отзыва к номеру
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("text",)