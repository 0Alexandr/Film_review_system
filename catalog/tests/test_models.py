from reviews.models import Review


def test_movie_and_review_are_linked(movie, review, user):
    """Проверяет создание фильма и связь с отзывом."""
    assert movie.pk is not None
    assert review.pk is not None
    assert review.movie == movie
    assert review.user == user
    assert movie.title == "Интерстеллар"
    assert movie.year == 2014
    assert str(movie) == "Интерстеллар (2014)"
    assert review in movie.reviews.all()


def test_movie_absolute_url_uses_slug(movie):
    """Проверяет адрес фильма по slug."""
    assert movie.get_absolute_url() == "/movies/slug/interstellar-test/"


def test_generated_title_length(movie):
    """Проверяет вычисляемую длину названия."""
    movie.title = "Новый фильм"
    movie.save(update_fields=["title"])
    movie.refresh_from_db()

    assert movie.title_length == len("Новый фильм")


def test_review_string_contains_rating(review):
    """Проверяет строковое представление отзыва."""
    assert str(review) == f"Review #{review.pk}: 9/10"


def test_cancel_marks_review(review):
    """Проверяет перевод отзыва в статус «отменён»."""
    review.cancel()
    review.refresh_from_db()

    assert review.status == Review.Status.CANCELLED
    assert review not in Review.objects.active()
