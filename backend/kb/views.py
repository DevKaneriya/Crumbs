from django.shortcuts import get_object_or_404
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import FAQ, PolicyPage, StoreInfo
from .serializers import FAQSerializer, PolicyPageListSerializer, PolicyPageSerializer


class PublicKBView(APIView):
    """Public, read-only. No authentication so an expired auth cookie never blocks policy pages."""
    authentication_classes = []
    permission_classes = [AllowAny]


class StoreInfoView(PublicKBView):
    """GET /api/kb/store-info/ -> {"email": "...", "phone": "...", ...}"""

    def get(self, request):
        return Response(StoreInfo.as_dict())


class PolicyPageListView(PublicKBView):
    """GET /api/kb/pages/"""

    def get(self, request):
        pages = PolicyPage.objects.filter(is_published=True)
        return Response(PolicyPageListSerializer(pages, many=True).data)


class PolicyPageDetailView(PublicKBView):
    """GET /api/kb/pages/<slug>/"""

    def get(self, request, slug):
        page = get_object_or_404(
            PolicyPage.objects.prefetch_related('sections'), slug=slug, is_published=True
        )
        return Response(PolicyPageSerializer(page).data)


class FAQListView(PublicKBView):
    """GET /api/kb/faqs/?category=returns"""

    def get(self, request):
        faqs = FAQ.objects.filter(is_published=True).select_related('related_page')
        category = request.query_params.get('category')
        if category:
            faqs = faqs.filter(category=category)
        return Response(FAQSerializer(faqs, many=True).data)
