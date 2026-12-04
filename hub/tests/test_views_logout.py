from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class LogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='john')
        self.client.force_login(self.user)

    def test_page_has_logout_form(self):
        response = self.client.get(reverse('index'))
        self.assertContains(response, f'<form method="post" action="{reverse("logout")}">')

    def test_logout_with_post(self):
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('index'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_with_get_is_not_allowed(self):
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)
