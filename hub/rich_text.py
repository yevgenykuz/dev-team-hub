"""
Rich text editing and HTML sanitizing, shared by the news, wiki and forum apps.

The same extension list configures the editor in the browser and the server-side sanitizer (nh3), so users can only
save the HTML the editor can produce. Anything else (scripts, event handlers, style attributes, ...) is removed.
"""
from functools import partial

from django_prose_editor.fields import ProseEditorField, ProseEditorFormField, create_sanitizer

EXTENSIONS = {
    'Bold': True,
    'Italic': True,
    'Strike': True,
    'Underline': True,
    'Subscript': True,
    'Superscript': True,
    'Code': True,
    'CodeBlock': True,
    'Heading': {'levels': [2, 3, 4, 5]},
    'BulletList': True,
    'OrderedList': True,
    'ListItem': True,
    'Blockquote': True,
    'HorizontalRule': True,
    'HardBreak': True,
    'Link': {'enableTarget': True, 'protocols': ['http', 'https', 'mailto']},
    'Table': True,
    'TableRow': True,
    'TableHeader': True,
    'TableCell': True,
    'History': True,
}

#: Clean an HTML string: keep only what the editor allows.
sanitize_html = create_sanitizer(EXTENSIONS)

#: Model field: rich text, sanitized when cleaned (model forms and the admin).
RichTextField = partial(ProseEditorField, extensions=EXTENSIONS, sanitize=True)

#: Form field: rich text, sanitized when the form is cleaned.
RichTextFormField = partial(ProseEditorFormField, extensions=EXTENSIONS, sanitize=True)
