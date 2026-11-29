from rest_framework import serializers

from .models import FAQ, PolicyPage, PolicySection


class PolicySectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PolicySection
        fields = [
            'id', 'order', 'anchor', 'layout', 'heading', 'icon', 'body', 'list_style',
            'items', 'footer', 'show_contact_details', 'cta_label', 'cta_link',
        ]


class PolicyPageSerializer(serializers.ModelSerializer):
    sections = PolicySectionSerializer(many=True, read_only=True)

    class Meta:
        model = PolicyPage
        fields = ['slug', 'title', 'intro', 'notice', 'updated_at', 'sections']


class PolicyPageListSerializer(serializers.ModelSerializer):
    class Meta:
        model = PolicyPage
        fields = ['slug', 'title', 'updated_at']


class FAQSerializer(serializers.ModelSerializer):
    related_page = serializers.SlugRelatedField(slug_field='slug', read_only=True)

    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer', 'category', 'related_page']
