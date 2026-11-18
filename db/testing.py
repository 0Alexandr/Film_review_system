"""Временная база SQLite для Django-тестов."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from django.test import TestCase
from django.utils.text import slugify

from catalog.models import Movie
from reviews.models import Review, User


class TemporaryDatabaseTestCase(TestCase):
    """Загружает исходные данные в изолированную тестовую базу Django."""

    @classmethod
    def setUpTestData(cls) -> None:
        data_dir = Path(__file__).resolve().parent.parent / "data"

        movies = json.loads(
            (data_dir / "movies.json").read_text(encoding="utf-8")
        )
        users = json.loads(
            (data_dir / "users.json").read_text(encoding="utf-8")
        )
        reviews = json.loads(
            (data_dir / "reviews.json").read_text(encoding="utf-8")
        )

        Movie.objects.bulk_create(
            [
                Movie(
                    id=item["movie_id"],
                    title=item["title"],
                    year=item["year"],
                    genre=item["genre"],
                    director=item.get("director") or None,
                    slug=(
                        f"{slugify(item['title'], allow_unicode=True)}"
                        f"-{item['movie_id']}"
                    ),
                )
                for item in movies
            ]
        )
        User.objects.bulk_create(
            [
                User(
                    id=item["user_id"],
                    name=item["name"],
                    registration_date=date.fromisoformat(
                        item["registration_date"]
                    ),
                )
                for item in users
            ]
        )
        Review.objects.bulk_create(
            [
                Review(
                    id=item["review_id"],
                    movie_id=item["movie_id"],
                    user_id=item["user_id"],
                    rating=item["rating"],
                    text=item.get("text") or None,
                    publication_date=date.fromisoformat(
                        item["publication_date"]
                    ),
                    recommended=item["recommended"],
                )
                for item in reviews
            ]
        )
