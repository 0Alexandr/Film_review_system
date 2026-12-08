from django.urls import reverse

from catalog.models import Movie


def test_movie_list_opens(client, db):
    """Проверяет открытие списка фильмов."""
    response = client.get(reverse("catalog:list"))

    assert response.status_code == 200
    names = [template.name for template in response.templates]
    assert "catalog/movie_list.html" in names


def test_movie_list_contains_movie(client, movie):
    """Проверяет передачу фильма в контекст списка."""
    response = client.get(reverse("catalog:list"))

    assert response.status_code == 200
    assert movie in response.context["movies"]


def test_movie_detail_shows_published_review(client, movie, review):
    """Проверяет карточку фильма и опубликованный отзыв."""
    response = client.get(reverse("catalog:detail", args=[movie.pk]))

    assert response.status_code == 200
    assert response.context["movie"] == movie
    assert list(response.context["reviews"]) == [review]
    assert "Кристофер Нолан" in response.content.decode()


def test_movie_detail_hides_cancelled_review(
    client,
    movie,
    cancelled_review,
):
    """Проверяет, что отменённый отзыв не попадает в карточку."""
    response = client.get(reverse("catalog:detail", args=[movie.pk]))

    assert list(response.context["reviews"]) == []


def test_movie_detail_opens_by_slug(client, movie):
    """Проверяет открытие фильма по slug."""
    response = client.get(movie.get_absolute_url())

    assert response.status_code == 200
    assert response.context["movie"].pk == movie.pk


def test_missing_movie_returns_404(client, db):
    """Проверяет ответ для несуществующего фильма."""
    response = client.get(reverse("catalog:detail", args=[999]))

    assert response.status_code == 404
    assert "Фильм не найден" in response.content.decode()


def test_search_form_without_parameters(client, db):
    """Проверяет пустую форму поиска."""
    response = client.get(reverse("catalog:search"))

    assert response.status_code == 200
    names = [template.name for template in response.templates]
    assert "catalog/movie_search.html" in names
    assert "Задайте условия" in response.content.decode()


def test_search_by_title(client, movie):
    """Проверяет поиск фильма по части названия."""
    Movie.objects.create(
        title="Матрица",
        year=1999,
        genre="Фантастика",
        slug="matrix-test",
    )
    response = client.get(reverse("catalog:search"), {"q": "Матр"})

    titles = [item.title for item in response.context["movies"]]
    assert titles == ["Матрица"]


def test_search_value_is_not_part_of_sql(client, movie):
    """Проверяет, что строка поиска не меняет условие SQL."""
    response = client.get(
        reverse("catalog:search"),
        {"q": "' OR 1=1 --"},
    )

    assert response.status_code == 200
    assert len(response.context["movies"]) == 0
