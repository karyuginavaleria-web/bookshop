from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from catalog.models import Author, Book, Genre, Publisher

User = get_user_model()

GENRES = ["Классика", "Фантастика", "Детектив", "Нон-фикшн", "Детская литература"]

AUTHORS = [
    "Лев Толстой", "Фёдор Достоевский", "Михаил Булгаков",
    "Братья Стругацкие", "Агата Кристи", "Джордж Оруэлл",
    "Антуан де Сент-Экзюпери", "Рэй Брэдбери", "Стивен Кинг",
]

PUBLISHERS = ["АСТ", "Эксмо", "Азбука", "Питер", "Молодая гвардия"]

# (title, genre, [authors], publisher, year, price, stock, age_rating)
BOOKS = [
    ("Война и мир", "Классика", ["Лев Толстой"], "АСТ", 1869, "1290", 12, 12),
    ("Анна Каренина", "Классика", ["Лев Толстой"], "Эксмо", 1877, "990", 8, 16),
    ("Преступление и наказание", "Классика", ["Фёдор Достоевский"], "Азбука", 1866, "890", 5, 16),
    ("Идиот", "Классика", ["Фёдор Достоевский"], "Азбука", 1869, "850", 3, 16),
    ("Мастер и Маргарита", "Классика", ["Михаил Булгаков"], "АСТ", 1967, "790", 10, 16),
    ("Собачье сердце", "Классика", ["Михаил Булгаков"], "АСТ", 1925, "490", 0, 12),
    ("Трудно быть богом", "Фантастика", ["Братья Стругацкие"], "АСТ", 1964, "690", 7, 16),
    ("Пикник на обочине", "Фантастика", ["Братья Стругацкие"], "АСТ", 1972, "620", 4, 16),
    ("1984", "Фантастика", ["Джордж Оруэлл"], "Азбука", 1949, "590", 15, 18),
    ("Скотный двор", "Фантастика", ["Джордж Оруэлл"], "Азбука", 1945, "450", 6, 16),
    ("451° по Фаренгейту", "Фантастика", ["Рэй Брэдбери"], "Эксмо", 1953, "550", 9, 16),
    ("Вино из одуванчиков", "Фантастика", ["Рэй Брэдбери"], "Эксмо", 1957, "610", 5, 12),
    ("Убийство в «Восточном экспрессе»", "Детектив", ["Агата Кристи"], "Эксмо", 1934, "520", 11, 16),
    ("И никого не стало", "Детектив", ["Агата Кристи"], "Эксмо", 1939, "540", 8, 16),
    ("Сияние", "Детектив", ["Стивен Кинг"], "АСТ", 1977, "780", 6, 18),
    ("Оно", "Детектив", ["Стивен Кинг"], "АСТ", 1986, "1190", 4, 18),
    ("Маленький принц", "Детская литература", ["Антуан де Сент-Экзюпери"], "Питер", 1943, "390", 20, 6),
    ("Гарри Поттер и философский камень", "Детская литература", [], "Молодая гвардия", 1997, "890", 14, 12),
    ("Sapiens. Краткая история человечества", "Нон-фикшн", [], "Питер", 2011, "1290", 7, 16),
    ("Думай медленно… решай быстро", "Нон-фикшн", [], "АСТ", 2011, "990", 9, 16),
    ("Атлант расправил плечи", "Нон-фикшн", [], "Азбука", 1957, "1490", 3, 16),
]


class Command(BaseCommand):
    help = "Заполняет каталог демонстрационными книгами и создаёт demo-пользователей"

    def handle(self, *args, **options):
        # Справочники
        genres = {name: Genre.objects.get_or_create(name=name)[0] for name in GENRES}
        authors = {name: Author.objects.get_or_create(name=name)[0] for name in AUTHORS}
        publishers = {name: Publisher.objects.get_or_create(name=name)[0] for name in PUBLISHERS}

        # Книги
        created_books = 0
        for title, genre, auths, publisher, year, price, stock, age in BOOKS:
            book, is_new = Book.objects.get_or_create(
                title=title,
                publisher=publishers[publisher],
                year=year,
                defaults={
                    "genre": genres[genre],
                    "price": Decimal(price),
                    "stock": stock,
                    "age_rating": age,
                    "description": f"Демонстрационное описание книги «{title}».",
                },
            )
            if auths:
                book.authors.set([authors[a] for a in auths])
            created_books += is_new

        # Пользователи
        buyer, _ = User.objects.get_or_create(
            username="buyer",
            defaults={"email": "buyer@example.com", "first_name": "Покупатель"},
        )
        buyer.set_password("buyer-pass-123")
        buyer.save()

        manager, _ = User.objects.get_or_create(
            username="manager",
            defaults={"email": "manager@example.com", "first_name": "Менеджер"},
        )
        manager.set_password("manager-pass-123")
        manager.is_staff = True
        manager.save()

        managers_group, _ = Group.objects.get_or_create(name="Менеджеры")
        perms = Permission.objects.filter(
            content_type__app_label="catalog",
            codename__in=["view_book", "change_book", "view_genre",
                          "view_author", "view_publisher"],
        )
        managers_group.permissions.set(perms)
        manager.groups.add(managers_group)

        self.stdout.write(self.style.SUCCESS(
            f"Готово. Новых книг: {created_books}. "
            f"Пользователи: buyer / buyer-pass-123, manager / manager-pass-123"
        ))