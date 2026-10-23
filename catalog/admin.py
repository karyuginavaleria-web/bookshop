from django.contrib import admin

from .models import Author, Book, Genre, Publisher


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "title", "genre", "publisher", "year",
        "price", "stock", "age_rating", "is_active",
    )
    list_editable = ("price", "stock", "is_active")
    list_filter = ("is_active", "genre", "age_rating", "publisher")
    search_fields = ("title", "description")
    list_select_related = ("genre", "publisher")
    filter_horizontal = ("authors",)
    readonly_fields = ("search_index", "created_at")
    fieldsets = (
        (None, {"fields": ("title", "genre", "authors", "publisher", "year")}),
        ("Описание", {"fields": ("description", "cover")}),
        ("Продажа", {"fields": ("price", "stock", "age_rating", "is_active")}),
        ("Служебное", {"fields": ("search_index", "created_at")}),
    )