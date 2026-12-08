from django.urls import reverse


def test_movie_list_url():
    """Проверяет URL списка фильмов."""
    assert reverse("catalog:list") == "/movies/"


def test_movie_search_url():
    """Проверяет URL поиска фильмов."""
    assert reverse("catalog:search") == "/movies/search/"


def test_movie_detail_url():
    """Проверяет URL карточки фильма."""
    assert reverse("catalog:detail", args=[3]) == "/movies/3/"
