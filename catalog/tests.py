import io

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from catalog.models import Movie
from db.testing import TemporaryDatabaseTestCase


class CatalogTests(TemporaryDatabaseTestCase):
    def test_movie_list_opens(self) -> None:
        response = self.client.get(reverse("catalog:list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/movie_list.html")
        self.assertTemplateUsed(response, "catalog/includes/movie_card.html")
        self.assertContains(response, "Интерстеллар")
        self.assertContains(response, "Всего фильмов: 5")

    def test_movie_without_reviews_is_listed(self) -> None:
        response = self.client.get(reverse("catalog:list"))

        self.assertContains(response, "Джокер")
        self.assertContains(response, "Оценок пока нет")

    def test_movie_detail_opens(self) -> None:
        response = self.client.get(reverse("catalog:detail", args=[1]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/movie_detail.html")
        self.assertContains(response, "Кристофер Нолан")
        self.assertEqual(len(response.context["reviews"]), 2)

    def test_movie_detail_opens_by_slug(self) -> None:
        movie = Movie.objects.get(pk=1)
        response = self.client.get(movie.get_absolute_url())

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["movie"].pk, movie.pk)

    def test_generated_title_length_is_updated(self) -> None:
        movie = Movie.objects.get(pk=1)
        movie.title = "Новый фильм"
        movie.save(update_fields=["title"])
        movie.refresh_from_db()

        self.assertEqual(movie.title_length, len("Новый фильм"))

    def test_movie_admin_is_available_to_superuser(self) -> None:
        admin_user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="test-password-123",
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("admin:catalog_movie_changelist"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, Movie.objects.get(pk=1).title)

    def test_missing_movie_returns_404(self) -> None:
        response = self.client.get(reverse("catalog:detail", args=[999]))

        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Фильм не найден", status_code=404)

    def test_search_form_without_parameters(self) -> None:
        response = self.client.get(reverse("catalog:search"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/movie_search.html")
        self.assertContains(response, "Задайте условия")

    def test_search_by_genre_and_rating(self) -> None:
        response = self.client.get(
            reverse("catalog:search"),
            {"genre": "Фантастика", "min_rating": "8"},
        )

        titles = [movie.title for movie in response.context["movies"]]
        self.assertEqual(titles, ["Интерстеллар", "Начало"])

    def test_search_by_title(self) -> None:
        response = self.client.get(reverse("catalog:search"), {"q": "Матр"})

        titles = [movie.title for movie in response.context["movies"]]
        self.assertEqual(titles, ["Матрица"])

    def test_search_value_is_not_part_of_sql(self) -> None:
        response = self.client.get(
            reverse("catalog:search"),
            {"q": "' OR 1=1 --"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["movies"]), 0)
        self.assertContains(response, "фильмы не найдены")

    def test_movie_poster_is_uploaded_and_shown(self) -> None:
        buffer = io.BytesIO()
        Image.new("RGB", (8, 8), "red").save(buffer, format="PNG")
        poster = SimpleUploadedFile(
            "poster.png",
            buffer.getvalue(),
            content_type="image/png",
        )
        response = self.client.post(
            reverse("catalog:update", args=[1]),
            {
                "title": "Интерстеллар",
                "year": 2014,
                "genre": "Фантастика",
                "director": "Кристофер Нолан",
                "poster": poster,
            },
        )
        movie = Movie.objects.get(pk=1)

        self.assertRedirects(response, movie.get_absolute_url())
        self.assertTrue(movie.poster.name.startswith("posters/"))
        page = self.client.get(movie.get_absolute_url())
        self.assertContains(page, movie.poster.url)
