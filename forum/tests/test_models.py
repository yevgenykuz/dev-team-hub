from django.test import TestCase

from forum.models import Category, Post, Topic, PAGE_LIMIT


class TopicSlugTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Support', description='Questions')

    def test_slug_ends_with_primary_key(self):
        topic = Topic.objects.create(subject='How do I log in?', category=self.category)
        self.assertEqual(topic.slug, f'how-do-i-log-in-{topic.pk}')
        topic.refresh_from_db()
        self.assertEqual(topic.slug, f'how-do-i-log-in-{topic.pk}')

    def test_topics_with_the_same_subject(self):
        first = Topic.objects.create(subject='Help', category=self.category)
        second = Topic.objects.create(subject='Help', category=self.category)
        self.assertNotEqual(first.slug, second.slug)

    def test_slug_does_not_change_on_save(self):
        topic = Topic.objects.create(subject='Original subject', category=self.category)
        slug = topic.slug
        topic.subject = 'Edited subject'
        topic.views = 5
        topic.save()
        topic.refresh_from_db()
        self.assertEqual(topic.slug, slug)


class PostTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name='Support', description='Questions')
        self.topic = Topic.objects.create(subject='Topic', category=category)

    def test_body_is_sanitized_on_save(self):
        post = Post.objects.create(
            topic=self.topic,
            body='<p onclick="alert(1)">Hi <strong>there</strong></p><script>alert(1)</script>'
                 '<img src=x onerror=alert(1)><a href="javascript:alert(1)">link</a>')
        post.refresh_from_db()
        self.assertEqual(post.body, '<p>Hi <strong>there</strong></p><a>link</a>')

    def test_absolute_url_points_to_the_right_page(self):
        # Primary keys above 256 used to break the position lookup (it compared ints with "is"):
        posts = [Post.objects.create(pk=1000 + i, topic=self.topic, body=f'<p>post {i}</p>')
                 for i in range(PAGE_LIMIT + 2)]
        self.assertTrue(posts[0].get_absolute_url().endswith(f'?page=1#{posts[0].pk}'))
        self.assertTrue(posts[PAGE_LIMIT - 1].get_absolute_url().endswith(f'?page=1#{posts[PAGE_LIMIT - 1].pk}'))
        self.assertTrue(posts[PAGE_LIMIT].get_absolute_url().endswith(f'?page=2#{posts[PAGE_LIMIT].pk}'))
        self.assertTrue(posts[-1].get_absolute_url().endswith(f'?page=2#{posts[-1].pk}'))
