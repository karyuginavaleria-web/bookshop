from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .models import Author, Book, Genre

BOOKS_PER_PAGE = 8

SORT_OPTIONS = {
    "name": ("title", "РџРѕ РЅР°Р·РІР°РЅРёСЋ"),
    "cheap": ("price", "РЎРЅР°С‡Р°Р»Р° РґРµС€С‘РІС‹Рµ"),
    "expensive": ("-price", "РЎРЅР°С‡Р°Р»Р° РґРѕСЂРѕРіРёРµ"),
    "new": ("-created_at", "РЎРЅР°С‡Р°Р»Р° РЅРѕРІС‹Рµ"),
}


def book_list(request, genre_pk=None):
    genre = None
    books = (
        Book.objects.filter(is_active=True)
        .select_related("genre", "publisher")
        .prefetch_related("authors")
    )

    if genre_pk:
        genre = get_object_or_404(Genre, pk=genre_pk)
        books = books.filter(genre=genre)

    query = request.GET.get("q", "").strip()
    if query:
        books = books.filter(search_index__contains=query.lower())

    author_id = request.GET.get("author", "").strip()
    if author_id.isdigit():
        books = books.filter(authors__id=int(author_id)).distinct()

    year = request.GET.get("year", "").strip()
    if year.isdigit():
        books = books.filter(year=int(year))

    sort = request.GET.get("sort", "name")
    if sort not in SORT_OPTIONS:
        sort = "name"
    books = books.order_by(SORT_OPTIONS[sort][0])

    page = Paginator(books, BOOKS_PER_PAGE).get_page(request.GET.get("page"))

    context = {
        "genre": genre,
        "page": page,
        "query": query,
        "sort": sort,
        "sort_options": SORT_OPTIONS,
        "authors": Author.objects.order_by("name"),
        "selected_author": author_id,
        "selected_year": year,
        "years": (
            Book.objects.filter(is_active=True)
            .values_list("year", flat=True)
            .distinct()
            .order_by("-year")
        ),
    }
    return render(request, "catalog/book_list.html", context)


def book_detail(request, pk):
    book = get_object_or_404(
        Book.objects.select_related("genre", "publisher").prefetch_related("authors"),
        pk=pk,
        is_active=True,
    )
    return render(request, "catalog/book_detail.html", {"book": book})
# Витрина каталога с поиском и фильтрами
