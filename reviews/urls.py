# reviews/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    BookViewSet, ReviewCreateAPIView, BookReviewListAPIView,
    TopBooksAPIView, UsersWithManyReviewsAPIView, MostActiveReviewerAPIView
)

router = DefaultRouter()
router.register(r'books', BookViewSet, basename='book')

urlpatterns = [

    path('books/top-rated/', TopBooksAPIView.as_view(), name='top-books'),
    path('books/<int:book_id>/reviews/', BookReviewListAPIView.as_view(), name='book-reviews'),
    path('reviews/', ReviewCreateAPIView.as_view(), name='create-review'),
    path('stats/users-with-many-reviews/', UsersWithManyReviewsAPIView.as_view(), name='stats-users-many'),
    path('stats/most-active-reviewer/', MostActiveReviewerAPIView.as_view(), name='stats-most-active'),

    path('', include(router.urls)),
]
