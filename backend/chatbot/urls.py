from django.urls import path

from .views import ChatConfigView, ChatFeedbackView, ChatHistoryView, ChatMessageView

urlpatterns = [
    path('config/', ChatConfigView.as_view(), name='chatbot_config'),
    path('message/', ChatMessageView.as_view(), name='chatbot_message'),
    path('history/', ChatHistoryView.as_view(), name='chatbot_history'),
    path('feedback/', ChatFeedbackView.as_view(), name='chatbot_feedback'),
]
