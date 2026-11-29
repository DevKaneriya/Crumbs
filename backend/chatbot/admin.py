from django.contrib import admin

from .models import ChatMessage, ChatSession, KnowledgeGap, Lead, SupportTicket


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    can_delete = False
    fields = ('created_at', 'role', 'content', 'tool_events', 'rating', 'is_error', 'latency_ms')
    readonly_fields = fields


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'message_count', 'created_at', 'last_activity')
    search_fields = ('id', 'user__email')
    readonly_fields = ('id', 'user', 'ip_address', 'user_agent', 'metadata', 'created_at', 'last_activity')
    inlines = [ChatMessageInline]

    @admin.display(description='Messages')
    def message_count(self, obj):
        return obj.messages.count()


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('reference', 'kind', 'status', 'order', 'contact_name', 'contact_phone', 'created_at')
    list_filter = ('kind', 'status')
    list_editable = ('status',)
    search_fields = ('subject', 'details', 'contact_name', 'contact_phone', 'contact_email', 'order__id')
    readonly_fields = ('session', 'user', 'created_at', 'updated_at')


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('reference', 'name', 'phone', 'email', 'occasion', 'quantity', 'status', 'created_at')
    list_filter = ('status',)
    list_editable = ('status',)
    search_fields = ('name', 'phone', 'email', 'occasion', 'requirements')
    readonly_fields = ('session', 'user', 'created_at', 'updated_at')


@admin.register(KnowledgeGap)
class KnowledgeGapAdmin(admin.ModelAdmin):
    list_display = ('question', 'note', 'resolved', 'created_at')
    list_filter = ('resolved',)
    list_editable = ('resolved',)
    search_fields = ('question',)
