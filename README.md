### BookReview
### Project Setup
python -m venv venv
venv/Scripts/activate

pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate

python manage.py runserver

### API ENDPOINTS
## http://127.0.0.1:8000/api/books/
[
    {
        "id": 3,
        "title": "Scared",
        "author": "John",
        "published_date": "2025-01-23",
        "isbn": "Do"
    },
    {
        "id": 2,
        "title": "Wise Man",
        "author": "Harmer",
        "published_date": "2025-01-23",
        "isbn": "Available"
    },
    {
        "id": 1,
        "title": "Think Big",
        "author": "Paul Hunter",
        "published_date": "2025-01-23",
        "isbn": "NA"
    },
    {
        "id": 4,
        "title": "An Intellectual Leader",
        "author": "William",
        "published_date": "2026-01-18",
        "isbn": "N10"
    }
]

## http://127.0.0.1:8000/api/books/1/reviews/
{
    "count": 2,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": 2,
            "user_name": "Usama",
            "rating": 4,
            "review_text": "good",
            "created_at": "2026-01-21T19:15:42.017405Z"
        },
        {
            "id": 1,
            "user_name": "Jamal",
            "rating": 4,
            "review_text": "Good Book",
            "created_at": "2026-01-21T18:56:03.889539Z"
        }
    ]
}

## http://127.0.0.1:8000/api/reviews/ [POST]
{
    "user": null,
    "book": null,
    "rating": null,
    "review_text": ""
}

## http://127.0.0.1:8000/api/books/top-rated/
[
    {
        "id": 3,
        "title": "Scared",
        "author": "John",
        "average_rating": 5.0,
        "reviews_count": 3
    },
    {
        "id": 1,
        "title": "Think Big",
        "author": "Paul Hunter",
        "average_rating": 4.0,
        "reviews_count": 2
    },
    {
        "id": 4,
        "title": "An Intellectual Leader",
        "author": "William",
        "average_rating": 3.5,
        "reviews_count": 2
    }
]

## http://127.0.0.1:8000/api/stats/most-active-reviewer/

{
    "id": 1,
    "name": "Jamal",
    "email": "m.jamalraja436@gmail.com",
    "num_reviews": 4
}

## Schema design decisions
## Models

# User

id, name, email

email is unique at DB-level to avoid duplicate user emails.

# Book

title, author, published_date, isbn

isbn is nullable and unique; many books in the dataset may have no ISBN.

# Review

user (FK → User), book (FK → Book), rating (1..5), review_text, created_at.

Unique constraint on (user, book) to prevent duplicate reviews by the same user on the same book.

Check constraint that rating >= 1 AND rating <= 5.

Indexes on book, user, and rating to support:

listing reviews for a book,

listing reviews by a user,

aggregations and ranking by rating.
Raw data

