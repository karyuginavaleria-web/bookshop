from rest_framework import serializers

from .models import Book, Genre


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ["id", "name"]


class BookSerializer(serializers.ModelSerializer):
    genre = serializers.CharField(source="genre.name")
    genre_id = serializers.IntegerField(read_only=True)
    authors = serializers.SlugRelatedField(many=True, read_only=True, slug_field="name")
    publisher = serializers.CharField(source="publisher.name")

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "genre",
            "genre_id",
            "authors",
            "publisher",
            "year",
            "description",
            "price",
            "stock",
            "age_rating",
            "cover",
        ]