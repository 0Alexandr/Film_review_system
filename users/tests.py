from django.contrib.auth import get_user_model
from django.core import mail
from django.test import override_settings
from django.urls import reverse

from db.testing import DEMO_PASSWORD, TemporaryDatabaseTestCase
from users.access import grant_permission, revoke_permission


class UserAccountTests(TemporaryDatabaseTestCase):
    def test_register_rejects_duplicate_login_and_mismatched_passwords(self):
        url = reverse("users:register")
        mismatch = self.client.post(url, {
            "username": "newuser",
            "name": "Новый",
            "email": "new@example.com",
            "password1": "Film-review-17",
            "password2": "Film-review-18",
        })
        self.assertEqual(mismatch.status_code, 200)
        self.assertContains(mismatch, "парол")

        duplicate = self.client.post(url, {
            "username": "user1",
            "name": "Алексей",
            "email": "other@example.com",
            "password1": "Film-review-17",
            "password2": "Film-review-17",
        })
        self.assertEqual(duplicate.status_code, 200)
        self.assertFalse(
            get_user_model().objects.filter(username="newuser").exists(),
        )

    def test_register_opens_done_page(self):
        response = self.client.post(reverse("users:register"), {
            "username": "newuser",
            "name": "Новый",
            "email": "new@example.com",
            "password1": "Film-review-17",
            "password2": "Film-review-17",
        })
        self.assertRedirects(response, reverse("users:register_done"))
        self.assertTrue(
            get_user_model().objects.filter(username="newuser").exists(),
        )

    def test_login_and_logout(self):
        response = self.client.post(reverse("users:login"), {
            "username": "user1",
            "password": DEMO_PASSWORD,
        })
        self.assertRedirects(response, reverse("homepage:index"))
        page = self.client.get(reverse("homepage:index"))
        self.assertContains(page, "Алексей")
        self.assertContains(page, "Выйти")

        logged_out = self.client.post(reverse("users:logout"))
        self.assertRedirects(logged_out, reverse("homepage:index"))
        anonymous = self.client.get(reverse("homepage:index"))
        self.assertContains(anonymous, "Войти")

    def test_profile_updates_name_and_keeps_login(self):
        user = get_user_model().objects.get(username="user1")
        self.client.force_login(user)
        response = self.client.post(reverse("users:profile"), {
            "name": "Алексей Иванов",
            "email": "alexey@example.com",
        })
        self.assertRedirects(response, reverse("users:profile"))
        user.refresh_from_db()
        self.assertEqual(user.name, "Алексей Иванов")
        self.assertEqual(user.username, "user1")
        self.assertEqual(user.email, "alexey@example.com")

    def test_anonymous_profile_redirects(self):
        response = self.client.get(reverse("users:profile"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("users:login"), response.url)

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    )
    def test_password_reset_sends_email(self):
        response = self.client.post(reverse("users:password_reset"), {
            "email": "user1@example.com",
        })
        self.assertRedirects(response, reverse("users:password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("password-reset", mail.outbox[0].body)

    def test_permission_can_be_granted_and_revoked(self):
        user = get_user_model().objects.get(username="user2")
        self.assertFalse(user.has_perm("reviews.cancel_review"))
        grant_permission(user, "cancel_review")
        user = get_user_model().objects.get(pk=user.pk)
        self.assertTrue(user.has_perm("reviews.cancel_review"))
        revoke_permission(user, "cancel_review")
        user = get_user_model().objects.get(pk=user.pk)
        self.assertFalse(user.has_perm("reviews.cancel_review"))
