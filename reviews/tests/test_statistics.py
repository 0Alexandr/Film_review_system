from django.urls import reverse


def test_statistics_page_opens(client, db):
    """Проверяет доступность страницы статистики."""
    response = client.get(reverse("reviews:statistics"))

    assert response.status_code == 200
    names = [template.name for template in response.templates]
    assert "reviews/statistics.html" in names


def test_statistics_counts_only_published_reviews(
    client,
    review,
    cancelled_review,
):
    """Проверяет, что в итогах нет отменённых отзывов."""
    response = client.get(reverse("reviews:statistics"))

    assert response.status_code == 200
    assert response.context["totals"]["reviews_count"] == 1
    assert response.context["min_reviews"] == 2
