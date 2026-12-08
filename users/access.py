"""Назначение и снятие разрешений из кода."""

from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType

from reviews.models import Review


def _permission(codename):
    return Permission.objects.get(
        content_type=ContentType.objects.get_for_model(Review),
        codename=codename,
    )


def grant_permission(user, codename):
    """Выдать пользователю разрешение модели Review."""
    user.user_permissions.add(_permission(codename))


def revoke_permission(user, codename):
    """Снять индивидуальное разрешение модели Review."""
    user.user_permissions.remove(_permission(codename))
