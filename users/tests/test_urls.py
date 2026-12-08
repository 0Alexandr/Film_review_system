from django.urls import reverse


def test_login_url():
    """Проверяет URL страницы входа."""
    assert reverse("users:login") == "/users/login/"


def test_logout_url():
    """Проверяет URL выхода."""
    assert reverse("users:logout") == "/users/logout/"


def test_register_url():
    """Проверяет URL регистрации."""
    assert reverse("users:register") == "/users/register/"


def test_profile_url():
    """Проверяет URL профиля."""
    assert reverse("users:profile") == "/users/profile/"


def test_password_reset_url():
    """Проверяет URL восстановления пароля."""
    assert reverse("users:password_reset") == "/users/password-reset/"
