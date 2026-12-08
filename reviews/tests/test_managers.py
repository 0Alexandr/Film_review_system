from datetime import date, timedelta

import pytest

from reviews.models import Review


def test_active_manager_returns_published_reviews(review):
    """Проверяет получение опубликованных отзывов."""
    assert review in Review.objects.active()


def test_active_manager_excludes_cancelled_reviews(cancelled_review):
    """Проверяет исключение отменённых отзывов."""
    assert cancelled_review not in Review.objects.active()


def test_cancelled_status_is_stored(cancelled_review):
    """Проверяет выборку отменённых отзывов по статусу."""
    cancelled = Review.objects.filter(status=Review.Status.CANCELLED)

    assert cancelled_review in cancelled
    assert cancelled_review not in Review.objects.active()


def test_publication_date_filter_keeps_selected_date(review):
    """Проверяет отбор отзывов по дате публикации."""
    selected = Review.objects.filter(
        publication_date=review.publication_date,
    )

    assert review in selected


def test_publication_date_filter_excludes_other_dates(review):
    """Проверяет, что отзыв не попадает на другую дату."""
    another_date = review.publication_date + timedelta(days=1)
    selected = Review.objects.filter(publication_date=another_date)

    assert review not in selected


def test_published_review_occupies_movie_for_author(review):
    """Проверяет, что опубликованный отзыв занимает фильм у автора."""
    occupied = Review.objects.active().filter(
        movie=review.movie,
        user=review.user,
    )

    assert occupied.exists()


def test_cancelled_review_does_not_occupy_movie(cancelled_review):
    """Проверяет, что отменённый отзыв не занимает фильм."""
    occupied = Review.objects.active().filter(
        movie=cancelled_review.movie,
        user=cancelled_review.user,
    )

    assert not occupied.exists()


@pytest.mark.parametrize(
    ("status", "is_active"),
    [
        (Review.Status.PUBLISHED, True),
        (Review.Status.CANCELLED, False),
    ],
)
def test_active_manager_matches_status(user, movie, status, is_active):
    """Проверяет фильтрацию менеджера по каждому статусу."""
    item = Review.objects.create(
        movie=movie,
        user=user,
        rating=8,
        text="Параметризованный отзыв",
        publication_date=date.today(),
        recommended=True,
        status=status,
    )

    assert (item in Review.objects.active()) is is_active
