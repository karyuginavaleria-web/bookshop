from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.book_list, name="book_list"),
    path("genre/<int:genre_pk>/", views.book_list, name="book_list_by_genre"),
    path("book/<int:pk>/", views.book_detail, name="detail"),
]