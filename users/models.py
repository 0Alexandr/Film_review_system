from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Учётная запись КиноОтзыва: логин Django и имя для экрана."""

    name = models.CharField("имя", max_length=150)
    REQUIRED_FIELDS = ["email", "name"]

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    def __str__(self):
        return self.name or self.username
