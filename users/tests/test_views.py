from django.contrib.auth import get_user_model
from django.core import mail
from django.test import override_settings
from django.urls import reverse

from users.access import grant_permission, revoke_permission


def test_login_page_opens(client, db):
    """Проверяет открытие страницы входа."""
    response = client.get(reverse("users:login"))

    assert response.status_code == 200


def test_user_can_login(client, user, user_password):
    """Проверяет успешный вход пользователя."""
    response = client.post(
        reverse("users:login"),
        {
            "username": user.username,
            "password": user_password,
        },
    )

    assert response.status_code == 302
    assert response.url == reverse("homepage:index")
    assert response.wsgi_request.user.is_authenticated


def test_user_cannot_login_with_wrong_password(client, user):
    """Проверяет отказ во входе при неправильном пароле."""
    response = client.post(
        reverse("users:login"),
        {
            "username": user.username,
            "password": "wrong_password",
        },
    )

    assert response.status_code == 200
    assert not response.wsgi_request.user.is_authenticated


def test_user_can_logout(authenticated_client):
    """Проверяет выход авторизованного пользователя."""
    response = authenticated_client.post(reverse("users:logout"))

    assert response.status_code == 302
    assert response.url == reverse("homepage:index")
    assert not response.wsgi_request.user.is_authenticated


def test_register_opens_done_page(client, db):
    """Проверяет регистрацию и переход на страницу завершения."""
    response = client.post(
        reverse("users:register"),
        {
            "username": "new_user",
            "name": "Новый пользователь",
            "email": "new_user@example.com",
            "password1": "Film-review-17",
            "password2": "Film-review-17",
        },
    )

    assert response.status_code == 302
    assert response.url == reverse("users:register_done")
    assert get_user_model().objects.filter(username="new_user").exists()


def test_profile_page_opens(authenticated_client, user):
    """Проверяет открытие профиля текущего пользователя."""
    response = authenticated_client.get(reverse("users:profile"))

    assert response.status_code == 200
    assert response.context["form"].instance == user


def test_user_can_update_profile(authenticated_client, user):
    """Проверяет изменение имени и почты без смены логина."""
    response = authenticated_client.post(
        reverse("users:profile"),
        {
            "name": "Обновлённое имя",
            "email": "updated@example.com",
        },
    )

    assert response.status_code == 302
    user.refresh_from_db()
    assert user.name == "Обновлённое имя"
    assert user.email == "updated@example.com"
    assert user.username == "test_user"


def test_anonymous_user_is_redirected_from_profile(client, db):
    """Проверяет перенаправление с профиля без авторизации."""
    response = client.get(reverse("users:profile"))

    assert response.status_code == 302
    assert response.url.startswith("/users/login/")


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
)
def test_password_reset_sends_email(client, user):
    """Проверяет отправку письма для восстановления пароля."""
    response = client.post(
        reverse("users:password_reset"),
        {"email": user.email},
    )

    assert response.status_code == 302
    assert response.url == reverse("users:password_reset_done")
    assert len(mail.outbox) == 1
    assert "password-reset" in mail.outbox[0].body


def test_permission_can_be_granted_and_revoked(user):
    """Проверяет выдачу и снятие права отмены отзыва."""
    assert not user.has_perm("reviews.cancel_review")
    grant_permission(user, "cancel_review")
    user = get_user_model().objects.get(pk=user.pk)
    assert user.has_perm("reviews.cancel_review")
    revoke_permission(user, "cancel_review")
    user = get_user_model().objects.get(pk=user.pk)
    assert not user.has_perm("reviews.cancel_review")
