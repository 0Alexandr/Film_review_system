def test_user_creation(user):
    """Проверяет создание пользователя."""
    assert user.pk is not None
    assert user.username == "test_user"
    assert user.email == "test_user@example.com"
    assert user.name == "Тестовый пользователь"


def test_user_password_is_hashed(user, user_password):
    """Проверяет хранение пароля в хешированном виде."""
    assert user.password != user_password
    assert user.check_password(user_password)


def test_user_str(user):
    """Проверяет строковое представление пользователя."""
    assert str(user) == user.name
