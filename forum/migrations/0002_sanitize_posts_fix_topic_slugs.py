from django.db import migrations
from django.template.defaultfilters import slugify


def sanitize_posts_and_fix_slugs(apps, schema_editor):
    from hub.rich_text import sanitize_html

    Post = apps.get_model('forum', 'Post')
    Topic = apps.get_model('forum', 'Topic')

    # Posts saved before server-side sanitizing may contain scripts or event handlers:
    for post in Post.objects.only('pk', 'body').iterator():
        clean = sanitize_html(post.body)
        if clean != post.body:
            Post.objects.filter(pk=post.pk).update(body=clean)

    # Topics created before the slug fix ended with "-None" until they were saved again:
    for topic in Topic.objects.filter(slug__endswith='-None').only('pk', 'subject'):
        Topic.objects.filter(pk=topic.pk).update(slug=f"{slugify(topic.subject)[:280]}-{topic.pk}")


class Migration(migrations.Migration):
    dependencies = [
        ('forum', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(sanitize_posts_and_fix_slugs, migrations.RunPython.noop),
    ]
