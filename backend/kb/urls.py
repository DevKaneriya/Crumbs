from django.urls import path

from .views import FAQListView, PolicyPageDetailView, PolicyPageListView, StoreInfoView

urlpatterns = [
    path('store-info/', StoreInfoView.as_view(), name='kb_store_info'),
    path('pages/', PolicyPageListView.as_view(), name='kb_pages'),
    path('pages/<slug:slug>/', PolicyPageDetailView.as_view(), name='kb_page_detail'),
    path('faqs/', FAQListView.as_view(), name='kb_faqs'),
]
