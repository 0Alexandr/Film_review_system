from django.db import models
from django.db.models.functions import Length
from django.urls import reverse


class Movie(models.Model):
    title = models.CharField("название", max_length=200)
    year = models.PositiveSmallIntegerField("год выпуска")
    genre = models.CharField("жанр", max_length=100)
    director = models.CharField(
        "режиссёр",
        max_length=200,
        null=True,
        blank=True,
    )
    slug = models.SlugField(
        "slug",
        max_length=220,
        unique=True,
    )
    title_length = models.GeneratedField(
        expression=Length("title"),
        output_field=models.PositiveSmallIntegerField(),
        db_persist=True,
    )

    class Meta:
        db_table = "movies"
        ordering = ["title"]
        verbose_name = "фильм"
        verbose_name_plural = "фильмы"

    def __str__(self):
        return f"{self.title} ({self.year})"

    def get_absolute_url(self):
        return reverse("catalog:detail_by_slug", kwargs={"slug": self.slug})
