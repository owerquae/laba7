from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.RoomListView.as_view(), name="room_list"),
    path("room/<int:pk>/", views.room_detail, name="room_detail"),
    path("room/<int:pk>/book/", views.book_room, name="book_room"),
    path("room/<int:pk>/review/", views.add_review, name="add_review"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="core/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]