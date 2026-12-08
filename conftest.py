"""Общие фикстуры pytest для КиноОтзыва."""

from datetime import date, timedelta

import pytest
from django.contrib.auth import get_user_model

from catalog.models import Movie
from reviews.models import Review

PASSWORD = "Film-review-17"


@pytest.fixture
def user_password():
    """Пароль тестовых учётных записей."""
    return PASSWORD


@pytest.fixture
def user(db):
    """Создаёт тестового пользователя."""
    return get_user_model().objects.create_user(
        username="test_user",
        email="test_user@example.com",
        password=PASSWORD,
        name="Тестовый пользователь",
    )


@pytest.fixture
def another_user(db):
    """Создаёт второго тестового пользователя."""
    return get_user_model().objects.create_user(
        username="another_user",
        email="another_user@example.com",
        password=PASSWORD,
        name="Другой пользователь",
    )


@pytest.fixture
def movie(db):
    """Создаёт тестовый фильм."""
    return Movie.objects.create(
        title="Интерстеллар",
        year=2014,
        genre="Фантастика",
        director="Кристофер Нолан",
        slug="interstellar-test",
    )


def _review(
    movie,
    owner,
    status,
    day_offset=1,
    rating=9,
    text="Сильный фильм",
    recommended=True,
):
    return Review.objects.create(
        movie=movie,
        user=owner,
        rating=rating,
        text=text,
        publication_date=date.today() + timedelta(days=day_offset),
        recommended=recommended,
        status=status,
    )


@pytest.fixture
def review(db, user, movie):
    """Создаёт опубликованный отзыв на будущую дату."""
    return _review(movie, user, Review.Status.PUBLISHED)


@pytest.fixture
def cancelled_review(db, user, movie):
    """Создаёт отменённый отзыв того же автора."""
    return _review(
        movie,
        user,
        Review.Status.CANCELLED,
        day_offset=3,
        rating=4,
        text="Отменённый отзыв",
        recommended=False,
    )


@pytest.fixture
def another_review(db, another_user, movie):
    """Создаёт опубликованный отзыв второго пользователя."""
    return _review(
        movie,
        another_user,
        Review.Status.PUBLISHED,
        day_offset=2,
        rating=7,
        text="Отзыв другого автора",
    )


@pytest.fixture
def authenticated_client(client, user):
    """Возвращает клиент с авторизованным пользователем."""
    client.force_login(user)
    return client
