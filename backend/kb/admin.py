from django.contrib import admin

from .models import FAQ, PolicyPage, PolicySection, StoreInfo


@admin.register(StoreInfo)
class StoreInfoAdmin(admin.ModelAdmin):
    list_display = ('label', 'value', 'key', 'display_order')
    list_editable = ('value', 'display_order')
    search_fields = ('key', 'label', 'value')


class PolicySectionInline(admin.StackedInline):
    model = PolicySection
    extra = 0
    fields = (
        ('order', 'anchor', 'layout'),
        ('heading', 'icon'),
        'body',
        ('list_style', 'items'),
        'footer',
        ('show_contact_details', 'cta_label', 'cta_link'),
        'keywords',
    )


@admin.register(PolicyPage)
class PolicyPageAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'is_published', 'include_in_assistant', 'updated_at')
    list_editable = ('is_published', 'include_in_assistant')
    inlines = [PolicySectionInline]


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'category', 'is_published', 'display_order')
    list_filter = ('category', 'is_published')
    list_editable = ('is_published', 'display_order')
    search_fields = ('question', 'answer', 'keywords')
