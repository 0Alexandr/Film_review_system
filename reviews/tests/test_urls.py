from django.urls import reverse


def test_review_list_url():
    """Проверяет URL списка отзывов."""
    assert reverse("reviews:list") == "/reviews/"


def test_review_detail_url():
    """Проверяет URL карточки отзыва."""
    assert reverse("reviews:detail", args=[5]) == "/reviews/5/"


def test_review_update_url():
    """Проверяет URL редактирования отзыва."""
    assert reverse("reviews:update", args=[5]) == "/reviews/5/edit/"


def test_review_create_url():
    """Проверяет URL создания отзыва."""
    assert reverse("reviews:create") == "/reviews/add/"


def test_review_cancel_url():
    """Проверяет URL отмены отзыва."""
    assert reverse("reviews:cancel", args=[5]) == "/reviews/5/cancel/"


def test_review_statistics_url():
    """Проверяет URL статистики отзывов."""
    assert reverse("reviews:statistics") == "/reviews/statistics/"
