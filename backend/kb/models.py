"""
Knowledge base: the single source of truth for store policies, store contact
details and FAQs.

The Angular policy pages (return & refund, track order, customized order,
terms, privacy, contact details) render from these tables, and the chatbot
reads the very same rows — so editing a policy in the Django admin updates the
website and the assistant at once.

Rich text convention (PolicyPage.intro / notice, PolicySection.body / footer /
items): plain text with a small set of inline HTML tags allowed —
<strong>, <em>, <a href="...">. Separate paragraphs in `body` with a blank line.
"""
import re

from django.db import models


_TAG_RE = re.compile(r'<[^>]+>')


def strip_tags(text: str) -> str:
    """Plain-text version of the rich text (used by the chatbot)."""
    if not text:
        return ''
    text = _TAG_RE.sub('', text)
    return (text.replace('&amp;', '&').replace('&nbsp;', ' ')
                .replace('&lt;', '<').replace('&gt;', '>'))


class StoreInfo(models.Model):
    """Key/value store details (email, phone, hours, address, FSSAI ...)."""
    key = models.SlugField(max_length=60, unique=True)
    label = models.CharField(max_length=100)
    value = models.TextField()
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'key']
        verbose_name = 'Store info'
        verbose_name_plural = 'Store info'

    def __str__(self):
        return f'{self.label}: {self.value}'

    @classmethod
    def as_dict(cls) -> dict:
        return dict(cls.objects.values_list('key', 'value'))


class PolicyPage(models.Model):
    slug = models.SlugField(max_length=80, unique=True,
                            help_text="Matches the website route, e.g. 'return-refund'.")
    title = models.CharField(max_length=150)
    intro = models.TextField(blank=True, help_text='Intro paragraph (inline HTML allowed).')
    notice = models.TextField(blank=True, help_text='Optional highlighted notice (inline HTML allowed).')
    is_published = models.BooleanField(default=True)
    include_in_assistant = models.BooleanField(
        default=True,
        help_text='Include the full text of this page in the chatbot system prompt '
                  '(keep on for short, frequently asked policies).')
    display_order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'title']

    def __str__(self):
        return self.title

    def to_plain_text(self) -> str:
        parts = [f'# {self.title}']
        if self.intro:
            parts.append(strip_tags(self.intro))
        if self.notice:
            parts.append(strip_tags(self.notice))
        for section in self.sections.all():
            text = section.to_plain_text()
            if text:
                parts.append(text)
        return '\n\n'.join(parts)


class PolicySection(models.Model):
    LAYOUT_SECTION = 'section'
    LAYOUT_STEPS = 'steps'
    LAYOUT_CARDS = 'cards'
    LAYOUT_CONTACT = 'contact'
    LAYOUT_CHOICES = (
        (LAYOUT_SECTION, 'Regular section'),
        (LAYOUT_STEPS, 'Numbered steps (items: [{"title", "text"}])'),
        (LAYOUT_CARDS, 'Info cards (items: [{"icon", "title", "text"}])'),
        (LAYOUT_CONTACT, 'Contact / call-to-action block'),
    )
    LIST_NONE = ''
    LIST_BULLET = 'bullet'
    LIST_NUMBERED = 'numbered'
    LIST_CHOICES = (
        (LIST_NONE, 'No list'),
        (LIST_BULLET, 'Bulleted list'),
        (LIST_NUMBERED, 'Numbered list'),
    )

    page = models.ForeignKey(PolicyPage, on_delete=models.CASCADE, related_name='sections')
    order = models.PositiveIntegerField(default=0)
    anchor = models.SlugField(max_length=80, blank=True,
                              help_text="Stable id for this section, e.g. 'cancellation'.")
    layout = models.CharField(max_length=20, choices=LAYOUT_CHOICES, default=LAYOUT_SECTION)
    heading = models.CharField(max_length=200, blank=True)
    icon = models.CharField(max_length=80, blank=True, help_text="Bootstrap icon class, e.g. 'bi bi-gift'.")
    body = models.TextField(blank=True, help_text='Paragraphs separated by a blank line (inline HTML allowed).')
    list_style = models.CharField(max_length=20, choices=LIST_CHOICES, blank=True, default=LIST_NONE)
    items = models.JSONField(default=list, blank=True,
                             help_text='List of strings, or objects for steps/cards layouts.')
    footer = models.TextField(blank=True, help_text='Text shown after the list (inline HTML allowed).')
    show_contact_details = models.BooleanField(
        default=False, help_text='Render the store email / phone / hours under this block.')
    cta_label = models.CharField(max_length=80, blank=True)
    cta_link = models.CharField(max_length=200, blank=True)
    keywords = models.CharField(max_length=255, blank=True,
                                help_text='Extra search words for the chatbot, comma separated.')

    class Meta:
        ordering = ['page', 'order', 'id']

    def __str__(self):
        return f'{self.page.title} — {self.heading or "(untitled)"}'

    def to_plain_text(self) -> str:
        parts = []
        if self.heading:
            parts.append(f'## {self.heading}')
        if self.body:
            parts.append(strip_tags(self.body))
        for idx, item in enumerate(self.items or [], start=1):
            if isinstance(item, dict):
                title = strip_tags(item.get('title', ''))
                text = strip_tags(item.get('text', ''))
                line = f'{title}: {text}' if title and text else (title or text)
            else:
                line = strip_tags(str(item))
            bullet = f'{idx}.' if self.list_style == self.LIST_NUMBERED or self.layout == self.LAYOUT_STEPS else '-'
            parts.append(f'{bullet} {line}')
        if self.footer:
            parts.append(strip_tags(self.footer))
        return '\n'.join(parts)


class FAQ(models.Model):
    CATEGORY_CHOICES = (
        ('orders', 'Orders'),
        ('shipping', 'Shipping & delivery'),
        ('returns', 'Returns, refunds & cancellation'),
        ('payments', 'Payments'),
        ('products', 'Products'),
        ('bulk', 'Bulk & customized orders'),
        ('account', 'Account'),
        ('general', 'General'),
    )

    question = models.CharField(max_length=255)
    answer = models.TextField(help_text='Inline HTML allowed.')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    keywords = models.CharField(max_length=255, blank=True)
    related_page = models.ForeignKey(PolicyPage, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='faqs')
    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'display_order', 'id']
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'

    def __str__(self):
        return self.question
