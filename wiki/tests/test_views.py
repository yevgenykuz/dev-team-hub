from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from wiki.models import Entry, Section


class WikiEntryVisibilityTests(TestCase):
    def setUp(self):
        section = Section.objects.create(name='Products', description='Our products')
        self.draft = Entry.objects.create(name='Draft', section=section, publish=False)
        self.url = reverse('wiki_entry', args=[self.draft.slug])

    def test_unpublished_entry_is_hidden(self):
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.client.force_login(User.objects.create_user(username='john'))
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_staff_can_preview_unpublished_entry(self):
        self.client.force_login(User.objects.create_user(username='admin', is_staff=True))
        self.assertEqual(self.client.get(self.url).status_code, 200)


class WikiFavoriteTests(TestCase):
    def setUp(self):
        section = Section.objects.create(name='Products', description='Our products')
        self.entry = Entry.objects.create(name='Product A', section=section, publish=True)
        self.user = User.objects.create_user(username='john')
        self.add_url = reverse('add_wiki_entry_as_favorite', args=[self.entry.slug])
        self.remove_url = reverse('remove_wiki_entry_as_favorite', args=[self.entry.slug])

    def test_anonymous_user_is_sent_to_login(self):
        response = self.client.post(self.add_url)
        self.assertRedirects(response, f"{reverse('login')}?next={self.add_url}")
        self.assertEqual(self.entry.favorite_by.count(), 0)

    def test_get_is_not_allowed(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.add_url).status_code, 405)
        self.assertEqual(self.client.get(self.remove_url).status_code, 405)
        self.assertEqual(self.entry.favorite_by.count(), 0)

    def test_add_and_remove_favorite(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.post(self.add_url), self.entry.get_absolute_url())
        self.assertIn(self.user, self.entry.favorite_by.all())
        self.assertRedirects(self.client.post(self.remove_url), self.entry.get_absolute_url())
        self.assertNotIn(self.user, self.entry.favorite_by.all())

    def test_unknown_entry_is_404(self):
        self.client.force_login(self.user)
        url = reverse('add_wiki_entry_as_favorite', args=['no-such-entry'])
        self.assertEqual(self.client.post(url).status_code, 404)

    def test_entry_page_uses_post_forms_with_csrf(self):
        self.client.force_login(self.user)
        response = self.client.get(self.entry.get_absolute_url())
        self.assertContains(response, f'<form method="post" action="{self.add_url}"')
        self.assertContains(response, 'csrfmiddlewaretoken')
