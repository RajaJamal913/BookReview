# reviews/views.py
from django.db import transaction, IntegrityError
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404

from rest_framework import serializers, viewsets, generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from .models import Book, Review, User

# -----------------------
# Serializers (in-file)
# -----------------------
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'email']

class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'published_date', 'isbn']

class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all())

    class Meta:
        model = Review
        fields = ['id', 'user', 'book', 'rating', 'review_text', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_rating(self, value):
        if not (1 <= value <= 5):
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def validate(self, attrs):
        user = attrs.get('user')
        book = attrs.get('book')
        if self.instance is None:
            # Pre-check for duplicate review
            if Review.objects.filter(user=user, book=book).exists():
                raise serializers.ValidationError("This user has already reviewed this book.")
        else:
            # Update: ensure uniqueness (if changing user/book)
            if (self.instance.user != user or self.instance.book != book) and Review.objects.filter(user=user, book=book).exclude(pk=self.instance.pk).exists():
                raise serializers.ValidationError("This user has already reviewed this book.")
        return attrs

    def create(self, validated_data):
        # atomic create to handle race conditions + DB unique constraint
        try:
            with transaction.atomic():
                return Review.objects.create(**validated_data)
        except IntegrityError:
            raise serializers.ValidationError("This user has already reviewed this book (race condition prevented).")

class ReviewListSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.name', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'user_name', 'rating', 'review_text', 'created_at']

# -----------------------
# Pagination
# -----------------------
class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

# -----------------------
# ORM helper functions (in-file)
# -----------------------
def get_top_books(limit: int = 3):
    qs = (
        Book.objects
            .annotate(avg_rating=Avg('reviews__rating'), reviews_count=Count('reviews'))
            .filter(reviews_count__gt=0)
            .order_by('-avg_rating', '-reviews_count')[:limit]
    )
    return [
        {
            'id': b.id,
            'title': b.title,
            'author': b.author,
            'average_rating': round(b.avg_rating or 0, 2),
            'reviews_count': b.reviews_count
        } for b in qs
    ]

def get_users_with_min_reviews(min_reviews: int = 6):
    qs = User.objects.annotate(num_reviews=Count('reviews')).filter(num_reviews__gte=min_reviews).order_by('-num_reviews')
    return [
        {'id': u.id, 'name': u.name, 'email': u.email, 'num_reviews': u.num_reviews}
        for u in qs
    ]

def get_most_active_reviewer():
    u = User.objects.annotate(num_reviews=Count('reviews')).order_by('-num_reviews').first()
    if not u or u.num_reviews == 0:
        return None
    return {'id': u.id, 'name': u.name, 'email': u.email, 'num_reviews': u.num_reviews}

def get_reviews_for_book(book_id: int):
    qs = Review.objects.filter(book_id=book_id).select_related('user').order_by('-rating', '-created_at')
    return [
        {
            'id': r.id,
            'user_id': r.user.id,
            'user_name': r.user.name,
            'rating': r.rating,
            'review_text': r.review_text,
            'created_at': r.created_at
        } for r in qs
    ]

# -----------------------
# Views / API endpoints
# -----------------------

# 1) Books: create, list, retrieve
class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    http_method_names = ['get', 'post', 'head', 'options']  # only create & read

# 2.1) Add a review to a book (only once per user per book)
class ReviewCreateAPIView(generics.CreateAPIView):
    serializer_class = ReviewSerializer
    queryset = Review.objects.all()

# 2.2) List reviews for a given book (paginated, highest rating first)
class BookReviewListAPIView(generics.ListAPIView):
    serializer_class = ReviewListSerializer
    pagination_class = StandardResultsSetPagination

    def get_queryset(self):
        book_id = self.kwargs['book_id']
        return Review.objects.filter(book_id=book_id).select_related('user').order_by('-rating', '-created_at')

# 2.3) Top 3 highest-rated books (from ORM helper)
class TopBooksAPIView(APIView):
    def get(self, request):
        data = get_top_books(limit=3)
        return Response(data)

# Extra: users-with-many-reviews & most-active-reviewer
class UsersWithManyReviewsAPIView(APIView):
    def get(self, request):
        try:
            min_reviews = int(request.query_params.get('min_reviews', 6))
        except ValueError:
            min_reviews = 6
        data = get_users_with_min_reviews(min_reviews)
        return Response(data)

class MostActiveReviewerAPIView(APIView):
    def get(self, request):
        data = get_most_active_reviewer()
        if data is None:
            return Response({'detail': 'No reviews yet'}, status=status.HTTP_204_NO_CONTENT)
        return Response(data)
