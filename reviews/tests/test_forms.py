from datetime import date, timedelta

from reviews.forms import ReviewForm


def _data(movie, publication_date, rating=8, text="Текст отзыва"):
    return {
        "movie": movie.pk,
        "rating": rating,
        "publication_date": publication_date.isoformat(),
        "recommended": "on",
        "text": text,
    }


def test_review_form_valid_data(user, movie):
    """Проверяет корректные данные нового отзыва."""
    publication_date = date.today() + timedelta(days=1)
    form = ReviewForm(
        data=_data(movie, publication_date),
        author=user,
    )

    assert form.is_valid()
    assert form.cleaned_data["publication_date"] == publication_date
    assert form.cleaned_data["movie"] == movie
    assert "user" not in form.fields


def test_review_form_rejects_past_date(user, movie):
    """Проверяет запрет публикации прошедшей датой."""
    publication_date = date.today() - timedelta(days=1)
    form = ReviewForm(
        data=_data(movie, publication_date),
        author=user,
    )

    assert not form.is_valid()
    assert form.errors


def test_review_form_rejects_rating_out_of_range(user, movie):
    """Проверяет запрет оценки вне диапазона 1–10."""
    publication_date = date.today() + timedelta(days=1)
    form = ReviewForm(
        data=_data(movie, publication_date, rating=11),
        author=user,
    )

    assert not form.is_valid()
    assert form.errors


def test_review_form_rejects_second_published_review(review):
    """Проверяет запрет второго опубликованного отзыва на фильм."""
    form = ReviewForm(
        data=_data(review.movie, review.publication_date, text="Повтор"),
        author=review.user,
    )

    assert not form.is_valid()
    assert form.errors


def test_review_form_accepts_movie_after_cancel(cancelled_review):
    """Проверяет, что отменённый отзыв не занимает фильм."""
    form = ReviewForm(
        data=_data(
            cancelled_review.movie,
            cancelled_review.publication_date,
            text="Новый отзыв",
        ),
        author=cancelled_review.user,
    )

    assert form.is_valid()


def test_review_form_accepts_current_review_on_edit(review):
    """Проверяет сохранение отзыва без конфликта с самим собой."""
    form = ReviewForm(
        data=_data(review.movie, review.publication_date, rating=6),
        instance=review,
    )

    assert form.is_valid()
    assert form.cleaned_data["rating"] == 6
