import uuid

from django.conf import settings
from django.db import models


class ChatSession(models.Model):
    """One conversation in the chat widget (guest or logged-in)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                             related_name='chat_sessions')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)
    # Server-side scratch state, e.g. orders verified by phone in this conversation.
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_activity']

    def __str__(self):
        who = self.user.email if self.user_id else 'guest'
        return f'Chat {str(self.id)[:8]} ({who})'


class ChatMessage(models.Model):
    ROLE_USER = 'user'
    ROLE_ASSISTANT = 'assistant'
    ROLE_CHOICES = ((ROLE_USER, 'User'), (ROLE_ASSISTANT, 'Assistant'))

    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    page_path = models.CharField(max_length=255, blank=True)
    # What the assistant did to produce this reply (tool names + arguments), for audits/analytics.
    tool_events = models.JSONField(default=list, blank=True)
    # UI payloads returned alongside the reply (product cards, client actions).
    cards = models.JSONField(default=list, blank=True)
    actions = models.JSONField(default=list, blank=True)
    rating = models.SmallIntegerField(null=True, blank=True, help_text='1 = helpful, -1 = not helpful')
    rating_comment = models.CharField(max_length=500, blank=True)
    is_error = models.BooleanField(default=False)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'id']

    def __str__(self):
        return f'[{self.role}] {self.content[:60]}'


class SupportTicket(models.Model):
    """Requests the assistant files for the team (it never changes orders itself)."""
    KIND_HANDOFF = 'handoff'
    KIND_CHOICES = (
        (KIND_HANDOFF, 'Talk to a human'),
    )
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('in_progress', 'In progress'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    )

    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    session = models.ForeignKey(ChatSession, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='tickets')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                             related_name='support_tickets')
    order = models.ForeignKey('orders.Order', on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='support_tickets')
    subject = models.CharField(max_length=200)
    details = models.TextField(blank=True)
    contact_name = models.CharField(max_length=120, blank=True)
    contact_phone = models.CharField(max_length=30, blank=True)
    contact_email = models.EmailField(blank=True)
    internal_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def reference(self) -> str:
        return f'T{self.pk:05d}' if self.pk else 'T-new'

    def __str__(self):
        return f'{self.reference} {self.get_kind_display()} — {self.subject}'


class Lead(models.Model):
    """Bulk / corporate / wedding / gifting enquiry captured by the assistant."""
    STATUS_CHOICES = (
        ('new', 'New'),
        ('contacted', 'Contacted'),
        ('quoted', 'Quoted'),
        ('won', 'Won'),
        ('lost', 'Lost'),
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    session = models.ForeignKey(ChatSession, on_delete=models.SET_NULL, null=True, blank=True, related_name='leads')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                             related_name='leads')
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    occasion = models.CharField(max_length=120, blank=True)
    quantity = models.CharField(max_length=120, blank=True)
    budget = models.CharField(max_length=120, blank=True)
    event_date = models.CharField(max_length=60, blank=True)
    products_of_interest = models.TextField(blank=True)
    requirements = models.TextField(blank=True)
    internal_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def reference(self) -> str:
        return f'L{self.pk:05d}' if self.pk else 'L-new'

    def __str__(self):
        return f'{self.reference} {self.name} — {self.occasion or "enquiry"}'


class KnowledgeGap(models.Model):
    """Questions the assistant could not answer — review these to improve the KB / catalog."""
    session = models.ForeignKey(ChatSession, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='knowledge_gaps')
    question = models.TextField()
    note = models.CharField(max_length=255, blank=True)
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.question[:80]
