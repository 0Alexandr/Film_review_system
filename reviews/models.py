from django.db import models

from catalog.models import Movie


class User(models.Model):
    name = models.CharField(max_length=150)
    registration_date = models.DateField()

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.name


class Review(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="reviews",
    )
    rating = models.PositiveSmallIntegerField()
    text = models.TextField(null=True, blank=True)
    publication_date = models.DateField()
    recommended = models.BooleanField(default=True)

    class Meta:
        db_table = "reviews"
        ordering = ["-publication_date", "-id"]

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
