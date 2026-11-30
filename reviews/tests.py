from django.urls import reverse
from django.utils import timezone

from db.testing import TemporaryDatabaseTestCase
from reviews.models import Review


class ReviewTests(TemporaryDatabaseTestCase):
    def test_review_list_opens(self) -> None:
        response = self.client.get(reverse("reviews:list"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reviews/review_list.html")
        self.assertTemplateUsed(
            response,
            "reviews/includes/review_verdict.html",
        )
        self.assertEqual(len(response.context["reviews"]), 5)
        self.assertEqual(response.context["page_obj"].paginator.count, 7)
        self.assertContains(response, "Рекомендует")
        self.assertContains(response, "Не рекомендует")

    def test_review_list_filter_by_verdict(self) -> None:
        response = self.client.get(
            reverse("reviews:list"),
            {"recommended": "0"},
        )

        reviews = response.context["reviews"]
        self.assertEqual([review.id for review in reviews], [4])

    def test_review_list_paginates_and_keeps_filter(self) -> None:
        response = self.client.get(
            reverse("reviews:list"),
            {"recommended": "1", "sort": "rating", "page": "2"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].number, 2)
        self.assertContains(
            response,
            "recommended=1&amp;sort=rating&amp;page=1",
        )

    def test_review_detail_opens(self) -> None:
        response = self.client.get(reverse("reviews:detail", args=[1]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reviews/review_detail.html")
        self.assertContains(response, "Сильная научная фантастика")
        self.assertContains(response, "22.09.2026")

    def test_missing_review_returns_404(self) -> None:
        response = self.client.get(reverse("reviews:detail", args=[999]))

        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Отзыв не найден", status_code=404)

    def test_statistics_page(self) -> None:
        response = self.client.get(reverse("reviews:statistics"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "reviews/statistics.html")
        self.assertEqual(response.context["totals"]["reviews_count"], 7)
        genres = {row["genre"]: row for row in response.context["genres"]}
        self.assertEqual(genres["Фантастика"]["movies_count"], 3)
        self.assertEqual(len(response.context["popular_movies"]), 3)

    def test_statistics_having_threshold(self) -> None:
        response = self.client.get(
            reverse("reviews:statistics"),
            {"min_reviews": "3"},
        )

        self.assertEqual(len(response.context["popular_movies"]), 0)
        self.assertContains(response, "Фильмов с таким числом отзывов нет")

    def test_invalid_filter_date_does_not_crash(self) -> None:
        response = self.client.get(
            reverse("reviews:list"),
            {"publication_date": "не-дата"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Введите правильную дату")

    def test_create_review_rejects_past_date_and_duplicate(self) -> None:
        url = reverse("reviews:create")
        past = self.client.post(url, {
            "movie": 1,
            "user": 3,
            "rating": 8,
            "publication_date": "2020-01-01",
            "recommended": "on",
            "text": "Поздно",
        })

        self.assertEqual(past.status_code, 200)
        self.assertContains(past, "прошедшей датой")
        self.assertEqual(Review.objects.count(), 7)

        duplicate = self.client.post(url, {
            "movie": 1,
            "user": 1,
            "rating": 8,
            "publication_date": timezone.localdate().isoformat(),
            "text": "Повтор",
        })

        self.assertEqual(duplicate.status_code, 200)
        self.assertContains(duplicate, "уже есть опубликованный отзыв")
        self.assertEqual(Review.objects.count(), 7)

    def test_edit_keeps_record_and_ignores_itself(self) -> None:
        review = Review.objects.get(pk=1)
        response = self.client.post(
            reverse("reviews:update", args=[review.pk]),
            {
                "movie": review.movie_id,
                "user": review.user_id,
                "rating": 6,
                "publication_date": review.publication_date.isoformat(),
                "text": "Обновлённый текст",
            },
        )

        self.assertRedirects(
            response,
            reverse("reviews:detail", args=[review.pk]),
        )
        review.refresh_from_db()
        self.assertEqual(review.rating, 6)
        self.assertEqual(review.text, "Обновлённый текст")
        self.assertEqual(Review.objects.count(), 7)

    def test_cancel_hides_review_and_frees_movie(self) -> None:
        review = Review.objects.get(pk=1)
        get_response = self.client.get(
            reverse("reviews:cancel", args=[review.pk]),
        )
        self.assertEqual(get_response.status_code, 405)

        response = self.client.post(
            reverse("reviews:cancel", args=[review.pk]),
        )
        self.assertRedirects(response, reverse("reviews:list"))
        review.refresh_from_db()
        self.assertEqual(review.status, Review.Status.CANCELLED)
        self.assertNotContains(
            self.client.get(reverse("reviews:list")),
            ">№1</a>",
        )

        created = self.client.post(reverse("reviews:create"), {
            "movie": review.movie_id,
            "user": review.user_id,
            "rating": 9,
            "publication_date": timezone.localdate().isoformat(),
            "recommended": "on",
            "text": "Новый отзыв после отмены",
        })
        self.assertEqual(created.status_code, 302)
        self.assertTrue(
            Review.objects.active().filter(
                movie_id=review.movie_id,
                user_id=review.user_id,
            ).exists(),
        )

    def test_missing_edit_page_returns_404(self) -> None:
        response = self.client.get(reverse("reviews:update", args=[999]))

        self.assertEqual(response.status_code, 404)
