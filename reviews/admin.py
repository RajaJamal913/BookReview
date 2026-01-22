# reviews/admin.py
from django.contrib import admin
from django.db.models import Avg, Count
from .models import User, Book, Review


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    fields = ('user', 'rating', 'review_text', 'created_at')
    readonly_fields = ('created_at',)
    raw_id_fields = ('user',)
    show_change_link = True


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'published_date', 'isbn', 'average_rating', 'reviews_count')
    search_fields = ('title', 'author', 'isbn')
    list_filter = ('published_date',)
    inlines = (ReviewInline,)
    readonly_fields = ('average_rating', 'reviews_count')
    ordering = ('-published_date', 'title')
    list_per_page = 25

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        qs = qs.annotate(avg_rating=Avg('reviews__rating'), reviews_count=Count('reviews'))
        return qs

    def average_rating(self, obj):
        # show rounded avg or '-' if none
        avg = getattr(obj, 'avg_rating', None)
        return round(avg, 2) if avg is not None else '-'
    average_rating.short_description = 'Avg Rating'
    average_rating.admin_order_field = 'avg_rating'

    def reviews_count(self, obj):
        return getattr(obj, 'reviews_count', 0)
    reviews_count.short_description = 'Reviews'
    reviews_count.admin_order_field = 'reviews_count'


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'reviews_count')
    search_fields = ('name', 'email')
    inlines = (ReviewInline,)
    ordering = ('name',)
    list_per_page = 25

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        qs = qs.annotate(reviews_count=Count('reviews'))
        return qs

    def reviews_count(self, obj):
        return getattr(obj, 'reviews_count', 0)
    reviews_count.short_description = 'Reviews'
    reviews_count.admin_order_field = 'reviews_count'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'short_book_title', 'short_user', 'rating', 'created_at')
    search_fields = ('review_text', 'book__title', 'user__name', 'user__email')
    list_filter = ('rating', 'created_at')
    readonly_fields = ('created_at',)
    raw_id_fields = ('book', 'user')
    ordering = ('-created_at',)
    list_per_page = 50

    def short_user(self, obj):
        return f"{obj.user.name} <{obj.user.email}>"
    short_user.short_description = 'Reviewer'
    short_user.admin_order_field = 'user__name'

    def short_book_title(self, obj):
        return obj.book.title if obj.book else '-'
    short_book_title.short_description = 'Book'
    short_book_title.admin_order_field = 'book__title'
