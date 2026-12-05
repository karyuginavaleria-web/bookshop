from rest_framework import permissions, viewsets
from rest_framework.routers import DefaultRouter

from .models import Book, Genre
from .serializers import BookSerializer, GenreSerializer


class GenreViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [permissions.AllowAny]


class BookViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        Book.objects.filter(is_active=True)
        .select_related("genre", "publisher")
        .prefetch_related("authors")
    )
    serializer_class = BookSerializer
    permission_classes = [permissions.AllowAny]


router = DefaultRouter()
router.register("genres", GenreViewSet)
router.register("books", BookViewSet)

urlpatterns = router.urls