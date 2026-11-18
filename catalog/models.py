from django.db import models


class Movie(models.Model):
    title = models.CharField(max_length=200)
    year = models.PositiveSmallIntegerField()
    genre = models.CharField(max_length=100)
    director = models.CharField(max_length=200, null=True, blank=True)

    class Meta:
        db_table = "movies"
        ordering = ["title"]

    def __str__(self):
        return f"{self.title} ({self.year})"
