from django.urls import reverse


def test_homepage_opens(client, db):
    """Проверяет доступность главной страницы."""
    response = client.get(reverse("homepage:index"))

    assert response.status_code == 200


def test_homepage_uses_correct_template(client, db):
    """Проверяет шаблон главной страницы."""
    response = client.get(reverse("homepage:index"))

    names = [template.name for template in response.templates]
    assert "homepage/index.html" in names
    assert "base.html" in names
    assert "includes/navigation.html" in names


def test_homepage_context_uses_database(client, movie, review):
    """Проверяет, что главная берёт фильм и отзыв из базы."""
    response = client.get(reverse("homepage:index"))

    assert response.status_code == 200
    assert response.context["site_name"] == "КиноОтзыв"
    assert response.context["movies_count"] == 1
    assert response.context["statistics"]["movies_count"] == 1
    assert list(response.context["top_movies"]) == [movie]
    assert list(response.context["latest_reviews"]) == [review]


def test_homepage_links_static_files(client, db):
    """Проверяет подключение статических файлов."""
    response = client.get(reverse("homepage:index"))

    assert "homepage/css/style.css" in response.content.decode()
    assert "homepage/js/main.js" in response.content.decode()
    assert "homepage/img/logo.svg" in response.content.decode()


def test_unknown_page_returns_404(client, db):
    """Проверяет ответ для неизвестного адреса."""
    response = client.get("/unknown-page/")

    assert response.status_code == 404
