from django.test import TestCase
from django.urls import reverse

from wiki.models import CustomField, Entry, Section


class SectionTests(TestCase):
    def test_absolute_url_is_the_carousel_slide(self):
        # Primary keys above 256 used to break the position lookup (it compared ints with "is"):
        sections = [Section.objects.create(pk=1000 + i, name=f'Section {i}', description='-', order_id=i)
                    for i in range(3)]
        for slide, section in enumerate(sections):
            self.assertEqual(section.get_absolute_url(), f"{reverse('wiki')}?slide={slide}")


class EntryWithoutSectionTests(TestCase):
    def test_entry_without_section(self):
        entry = Entry.objects.create(name='Orphan entry', section=None)
        self.assertEqual(entry.slug, 'orphan-entry')
        self.assertEqual(str(entry), 'Orphan entry')

    def test_entry_slug_with_section(self):
        section = Section.objects.create(name='Products', description='-')
        entry = Entry.objects.create(name='Product A', section=section)
        self.assertEqual(entry.slug, 'products-product-a')
        self.assertEqual(str(entry), '[Products] Product A')

    def test_custom_field_without_type(self):
        field = CustomField.objects.create(name='Owner', type=None, value='<p>Team A</p>')
        self.assertEqual(field.slug, 'owner')
        self.assertEqual(str(field), 'Owner')
