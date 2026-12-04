from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from forum.models import Category, Post, Topic

XSS_BODY = '<p>Hello</p><script>alert(1)</script><img src=x onerror=alert(1)>'


class ForumViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='john')
        self.category = Category.objects.create(name='Support', description='Questions')
        self.client.force_login(self.user)

    def test_new_topic_body_is_sanitized(self):
        response = self.client.post(reverse('new_topic', args=[self.category.slug]),
                                    {'subject': 'XSS attempt', 'body': XSS_BODY})
        topic = Topic.objects.get(subject='XSS attempt')
        self.assertRedirects(response, topic.get_absolute_url())
        self.assertEqual(topic.post_set.get().body, '<p>Hello</p>')

    def test_reply_is_sanitized_and_redirects_to_the_topic(self):
        topic = Topic.objects.create(subject='Topic', category=self.category, created_by=self.user)
        Post.objects.create(topic=topic, body='<p>first</p>', updated_by=self.user)
        response = self.client.post(reverse('reply_topic', args=[self.category.slug, topic.slug]),
                                    {'body': XSS_BODY})
        reply = topic.post_set.latest('pk')
        self.assertEqual(reply.body, '<p>Hello</p>')
        self.assertRedirects(response, f'{topic.get_absolute_url()}?page=1#{reply.pk}')

    def test_topic_page_renders_and_counts_one_view_per_session(self):
        topic = Topic.objects.create(subject='Topic', category=self.category)
        Post.objects.create(topic=topic, body='<p>first</p>')
        for _ in range(2):
            response = self.client.get(topic.get_absolute_url())
            self.assertContains(response, '<p>first</p>', html=True)
        topic.refresh_from_db()
        self.assertEqual(topic.views, 1)

    def test_new_topic_page_loads_the_editor(self):
        response = self.client.get(reverse('new_topic', args=[self.category.slug]))
        self.assertContains(response, 'type="importmap"')
        self.assertContains(response, 'django_prose_editor/editor.js')

    def test_only_the_author_can_edit_a_post(self):
        other = User.objects.create_user(username='jane')
        topic = Topic.objects.create(subject='Topic', category=self.category)
        post = Post.objects.create(topic=topic, body='<p>mine</p>', updated_by=other)
        url = reverse('edit_post', args=[self.category.slug, topic.slug, post.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
