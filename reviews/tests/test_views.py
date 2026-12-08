from datetime import date, timedelta

from django.urls import reverse

from catalog.models import Movie
from reviews.models import Review


def _payload(movie, publication_date, rating=8, text="Текст"):
    return {
        "movie": movie.pk,
        "rating": rating,
        "publication_date": publication_date.isoformat(),
        "recommended": "on",
        "text": text,
    }


def test_review_list_opens(authenticated_client):
    """Проверяет открытие списка отзывов."""
    response = authenticated_client.get(reverse("reviews:list"))

    assert response.status_code == 200
    assert "reviews" in response.context


def test_review_list_contains_user_review(authenticated_client, review):
    """Проверяет отображение отзыва текущего пользователя."""
    response = authenticated_client.get(reverse("reviews:list"))
    reviews = list(response.context["reviews"])

    assert response.status_code == 200
    assert reviews == [review]
    assert review.movie.title in response.content.decode()


def test_user_sees_only_own_reviews(
    authenticated_client,
    review,
    another_review,
):
    """Проверяет, что чужой отзыв не попадает в список."""
    response = authenticated_client.get(reverse("reviews:list"))
    review_ids = [item.pk for item in response.context["reviews"]]

    assert response.status_code == 200
    assert len(review_ids) == 1
    assert review.pk in review_ids
    assert another_review.pk not in review_ids


def test_second_user_sees_own_review(client, another_user, another_review):
    """Проверяет список от имени второго пользователя."""
    client.force_login(another_user)
    response = client.get(reverse("reviews:list"))
    review_ids = [item.pk for item in response.context["reviews"]]

    assert another_review.pk in review_ids
    assert len(review_ids) == 1


def test_review_detail_opens(authenticated_client, review):
    """Проверяет открытие собственного отзыва."""
    response = authenticated_client.get(
        reverse("reviews:detail", args=[review.pk]),
    )

    assert response.status_code == 200
    assert response.context["review"] == review
    assert review.movie.title in response.content.decode()


def test_missing_review_returns_404(authenticated_client):
    """Проверяет ответ для несуществующего отзыва."""
    response = authenticated_client.get(
        reverse("reviews:detail", args=[999]),
    )

    assert response.status_code == 404


def test_user_cannot_open_another_users_review(
    authenticated_client,
    another_review,
):
    """Проверяет запрет просмотра чужого отзыва."""
    response = authenticated_client.get(
        reverse("reviews:detail", args=[another_review.pk]),
    )

    assert response.status_code == 404


def test_user_cannot_edit_another_users_review(
    authenticated_client,
    another_review,
):
    """Проверяет запрет редактирования чужого отзыва."""
    response = authenticated_client.get(
        reverse("reviews:update", args=[another_review.pk]),
    )

    assert response.status_code == 404
    another_review.refresh_from_db()
    assert another_review.rating == 7
    assert another_review.text == "Отзыв другого автора"


def test_user_cannot_cancel_another_users_review(
    authenticated_client,
    another_review,
):
    """Проверяет запрет отмены чужого отзыва."""
    response = authenticated_client.post(
        reverse("reviews:cancel", args=[another_review.pk]),
    )

    another_review.refresh_from_db()
    assert response.status_code == 404
    assert another_review.status == Review.Status.PUBLISHED


def test_anonymous_user_cannot_open_reviews(client, db):
    """Проверяет запрет списка отзывов без входа."""
    response = client.get(reverse("reviews:list"))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


def test_anonymous_user_cannot_open_review_detail(client, review):
    """Проверяет запрет карточки отзыва без входа."""
    response = client.get(reverse("reviews:detail", args=[review.pk]))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


def test_get_cancel_does_not_change_status(authenticated_client, review):
    """Проверяет, что GET не отменяет отзыв."""
    response = authenticated_client.get(
        reverse("reviews:cancel", args=[review.pk]),
    )

    review.refresh_from_db()
    assert response.status_code == 405
    assert review.status == Review.Status.PUBLISHED


def test_post_cancel_changes_status(authenticated_client, review):
    """Проверяет отмену отзыва методом POST."""
    response = authenticated_client.post(
        reverse("reviews:cancel", args=[review.pk]),
    )

    review.refresh_from_db()
    assert response.status_code == 302
    assert response.url == reverse("reviews:list")
    assert review.status == Review.Status.CANCELLED


def test_cancel_of_cancelled_review_keeps_status(
    authenticated_client,
    cancelled_review,
):
    """Проверяет, что повторная отмена не меняет запись."""
    response = authenticated_client.post(
        reverse("reviews:cancel", args=[cancelled_review.pk]),
    )

    cancelled_review.refresh_from_db()
    assert response.status_code == 404
    assert cancelled_review.status == Review.Status.CANCELLED


def test_edit_keeps_author_and_does_not_create_row(
    authenticated_client,
    review,
):
    """Проверяет изменение своего отзыва без новой записи."""
    count_before = Review.objects.count()
    response = authenticated_client.post(
        reverse("reviews:update", args=[review.pk]),
        _payload(
            review.movie,
            review.publication_date,
            rating=6,
            text="Обновлённый текст",
        ),
    )

    review.refresh_from_db()
    assert response.status_code == 302
    assert review.rating == 6
    assert review.text == "Обновлённый текст"
    assert review.user.username == "test_user"
    assert review.movie.title == "Интерстеллар"
    assert Review.objects.count() == count_before


def test_create_review_after_cancel_frees_movie(
    authenticated_client,
    cancelled_review,
):
    """Проверяет новый отзыв после отмены предыдущего."""
    publication_date = date.today() + timedelta(days=1)
    response = authenticated_client.post(
        reverse("reviews:create"),
        _payload(
            cancelled_review.movie,
            publication_date,
            rating=9,
            text="Новый отзыв после отмены",
        ),
    )

    assert response.status_code == 302
    assert Review.objects.active().filter(
        movie=cancelled_review.movie,
        user=cancelled_review.user,
    ).exists()


def test_review_list_paginates_and_keeps_filter(
    authenticated_client,
    user,
):
    """Проверяет вторую страницу списка и сохранение фильтра."""
    for index in range(6):
        film = Movie.objects.create(
            title=f"Фильм {index}",
            year=2000 + index,
            genre="Драма",
            slug=f"film-{index}",
        )
        Review.objects.create(
            movie=film,
            user=user,
            rating=6,
            text=f"Отзыв {index}",
            publication_date=date.today() + timedelta(days=1),
            recommended=False,
            status=Review.Status.PUBLISHED,
        )

    response = authenticated_client.get(
        reverse("reviews:list"),
        {"recommended": "0", "sort": "rating", "page": "2"},
    )
    html = response.content.decode()

    assert response.status_code == 200
    assert response.context["page_obj"].number == 2
    assert "recommended=0" in html
    assert "sort=rating" in html
