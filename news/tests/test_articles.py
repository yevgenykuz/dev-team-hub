import datetime
from unittest import mock

from django.contrib.auth.models import User
from django.test import TestCase

from news.models import Article


class ArticleTests(TestCase):
    def test_slug_does_not_change_on_later_edits(self):
        article = Article.objects.create(title='Release 1.0', body='<p>notes</p>')
        slug = article.slug
        tomorrow = datetime.date.today() + datetime.timedelta(days=1)
        with mock.patch('news.models.datetime.date') as fake_date:
            fake_date.today.return_value = tomorrow
            article.title = 'Release 1.0 (edited)'
            article.save()
        article.refresh_from_db()
        self.assertEqual(article.slug, slug)

    def test_unpublished_article_is_hidden(self):
        article = Article.objects.create(title='Draft', body='<p>secret</p>', publish=False)
        self.assertEqual(self.client.get(article.get_absolute_url()).status_code, 404)

    def test_staff_can_preview_unpublished_article(self):
        article = Article.objects.create(title='Draft', body='<p>secret</p>', publish=False)
        self.client.force_login(User.objects.create_user(username='admin', is_staff=True))
        self.assertEqual(self.client.get(article.get_absolute_url()).status_code, 200)

    def test_published_article_is_shown(self):
        article = Article.objects.create(title='News', body='<p>hello</p>', publish=True)
        self.assertContains(self.client.get(article.get_absolute_url()), '<p>hello</p>', html=True)
