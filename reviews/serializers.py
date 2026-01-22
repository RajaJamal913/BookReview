from rest_framework import serializers
from .models import Book, Review, User
from django.db import IntegrityError, transaction

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'email']

class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'published_date', 'isbn']

class ReviewSerializer(serializers.ModelSerializer):
    # Accept user by id (or nested object if you want to create user inline)
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all())

    class Meta:
        model = Review
        fields = ['id', 'user', 'book', 'rating', 'review_text', 'created_at']
        read_only_fields = ['created_at', 'id']

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def validate(self, attrs):
        # ensure a user cannot review the same book more than once (pre-check)
        user = attrs.get('user')
        book = attrs.get('book')
        # If updating an existing instance, allow if it's the same instance
        if self.instance is None:
            if Review.objects.filter(user=user, book=book).exists():
                raise serializers.ValidationError("This user has already reviewed this book.")
        else:
            # for updates: if user/book change, also check uniqueness
            if (self.instance.user != user or self.instance.book != book) and Review.objects.filter(user=user, book=book).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("This user has already reviewed this book.")
        return attrs

    def create(self, validated_data):
        # safe creation: handle race condition using transaction and DB unique constraint
        try:
            with transaction.atomic():
                review = Review.objects.create(**validated_data)
                return review
        except IntegrityError:
            raise serializers.ValidationError("This user has already reviewed this book (race-condition prevented).")
