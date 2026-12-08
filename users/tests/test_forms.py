from users.forms import CustomUserCreationForm, UserProfileForm


def _registration(**overrides):
    data = {
        "username": "new_user",
        "email": "new_user@example.com",
        "name": "Новый пользователь",
        "password1": "Film-review-17",
        "password2": "Film-review-17",
    }
    data.update(overrides)
    return data


def test_registration_form_valid_data(db):
    """Проверяет корректность данных регистрации."""
    form = CustomUserCreationForm(data=_registration())

    assert form.is_valid()


def test_registration_form_rejects_different_passwords(db):
    """Проверяет несовпадение пароля и его подтверждения."""
    form = CustomUserCreationForm(
        data=_registration(password2="Film-review-18"),
    )

    assert not form.is_valid()
    assert form.errors


def test_registration_form_rejects_existing_username(user):
    """Проверяет запрет повторной регистрации с тем же логином."""
    form = CustomUserCreationForm(
        data=_registration(username=user.username),
    )

    assert not form.is_valid()
    assert form.errors


def test_registration_form_rejects_existing_email(user):
    """Проверяет запрет повторной почты."""
    form = CustomUserCreationForm(
        data=_registration(email=user.email),
    )

    assert not form.is_valid()
    assert form.errors


def test_registration_form_rejects_short_name(db):
    """Проверяет минимальную длину имени."""
    form = CustomUserCreationForm(data=_registration(name="А"))

    assert not form.is_valid()
    assert form.errors


def test_profile_form_does_not_include_username():
    """Проверяет, что логин нельзя сменить через профиль."""
    form = UserProfileForm()

    assert "username" not in form.fields
    assert "name" in form.fields
    assert "email" in form.fields
