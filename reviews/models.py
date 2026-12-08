from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg, Count, Q

from catalog.models import Movie


class ReviewQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=self.model.Status.PUBLISHED)


class ReviewManager(models.Manager.from_queryset(ReviewQuerySet)):
    """objects.active() возвращает только опубликованные отзывы."""


def published_movie_annotations():
    published = Q(reviews__status=Review.Status.PUBLISHED)
    return {
        "reviews_count": Count("reviews", filter=published),
        "average_rating": Avg("reviews__rating", filter=published),
    }


class Review(models.Model):
    class Status(models.TextChoices):
        PUBLISHED = "published", "Опубликован"
        CANCELLED = "cancelled", "Отменён"

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reviews",
        verbose_name="автор",
    )
    rating = models.PositiveSmallIntegerField(
        "оценка",
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    text = models.TextField("текст", null=True, blank=True)
    publication_date = models.DateField("дата публикации")
    recommended = models.BooleanField("рекомендует", default=True)
    status = models.CharField(
        "статус",
        max_length=10,
        choices=Status.choices,
        default=Status.PUBLISHED,
    )

    objects = ReviewManager()

    class Meta:
        db_table = "reviews"
        ordering = ["-publication_date", "-id"]
        verbose_name = "отзыв"
        verbose_name_plural = "отзывы"
        permissions = [
            ("cancel_review", "Может отменять любые отзывы"),
        ]

    @property
    def movie_title(self):
        return self.movie.title

    @property
    def genre(self):
        return self.movie.genre

    @property
    def user_name(self):
        return self.user.name

    def __str__(self):
        return f"Review #{self.pk}: {self.rating}/10"

    def cancel(self):
        self.status = self.Status.CANCELLED
        self.save(update_fields=["status"])
