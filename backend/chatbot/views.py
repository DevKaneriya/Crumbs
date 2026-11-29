import logging
import re
import time
import uuid

from django.conf import settings
from django.core.cache import cache
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import AuthenticationFailed, InvalidToken, TokenError

from accounts.authentication import CookieJWTAuthentication
from kb.models import StoreInfo

from .agent import AssistantError, run_turn
from .context import ChatContext
from .llm import is_configured
from .models import ChatMessage, ChatSession

logger = logging.getLogger('chatbot')

MAX_MESSAGE_CHARS = 1000

CUSTOMER_QUICK_REPLIES = [
    'Help me choose a mukhwas',
    'Sugar-free options',
    'Where is my order?',
    'Return & refund policy',
    'Bulk / wedding order',
    'Talk to a human',
]
STAFF_QUICK_REPLIES = [
    "Today's sales summary",
    'Pending COD orders older than 2 days',
    'What is out of stock?',
    'Top products this month',
    'Open support requests & leads',
]


class OptionalCookieJWTAuthentication(CookieJWTAuthentication):
    """Like the site's cookie auth, but an expired/invalid cookie means 'guest' instead of a 401."""

    def authenticate(self, request):
        try:
            return super().authenticate(request)
        except (InvalidToken, AuthenticationFailed, TokenError):
            return None


def _client_ip(request) -> str | None:
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    ip = forwarded.split(',')[0].strip() if forwarded else request.META.get('REMOTE_ADDR')
    return ip or None


def _rate_limited(key: str, limit: int, window: int) -> bool:
    """Fixed-window counter in the Django cache. Fails open if the cache (Redis) is unavailable."""
    cache_key = f'chatbot:rl:{key}'
    try:
        if cache.add(cache_key, 1, timeout=window):
            return False
        try:
            count = cache.incr(cache_key)
        except ValueError:  # key expired between add() and incr()
            cache.set(cache_key, 1, timeout=window)
            return False
        return count > limit
    except Exception:
        logger.warning('Chatbot rate limiter unavailable (cache error); allowing request', exc_info=True)
        return False


def _contact_fallback() -> dict:
    info = StoreInfo.as_dict()
    digits = re.sub(r'\D', '', info.get('phone_e164', ''))
    return {
        'email': info.get('email'),
        'phone': info.get('phone'),
        'whatsapp': info.get('whatsapp'),
        'whatsappUrl': f'https://wa.me/{digits}' if digits else None,
        'hours': f"{info.get('business_days', '')}, {info.get('business_hours', '')}",
    }


def _session_for(request, session_id) -> ChatSession | None:
    """Return the session if this requester may use it (owner, or a guest session)."""
    if not session_id:
        return None
    try:
        session = ChatSession.objects.get(id=uuid.UUID(str(session_id)))
    except (ChatSession.DoesNotExist, ValueError):
        return None
    user = request.user if request.user.is_authenticated else None
    if session.user_id and (not user or session.user_id != user.id):
        return None  # someone else's conversation
    return session


def _serialize(m: ChatMessage) -> dict:
    return {
        'id': m.id, 'role': m.role, 'content': m.content, 'cards': m.cards, 'actions': m.actions,
        'rating': m.rating, 'isError': m.is_error, 'createdAt': m.created_at.isoformat(),
    }


class ChatAPIView(APIView):
    authentication_classes = [OptionalCookieJWTAuthentication]
    permission_classes = [AllowAny]


class ChatConfigView(ChatAPIView):
    """GET /api/chatbot/config/ — whether the widget should show, plus greeting & quick replies."""

    def get(self, request):
        is_staff = request.user.is_authenticated and request.user.is_staff
        return Response({
            'enabled': is_configured(),
            'assistantName': settings.CHATBOT_ASSISTANT_NAME,
            'greeting': ("Hi! I'm the Crumbs assistant 👋 I can help you pick the perfect mukhwas, track an "
                         'order, or answer questions about delivery and returns.'),
            'quickReplies': STAFF_QUICK_REPLIES + CUSTOMER_QUICK_REPLIES[:2] if is_staff else CUSTOMER_QUICK_REPLIES,
            'contact': _contact_fallback(),
        })


class ChatMessageView(ChatAPIView):
    """
    POST /api/chatbot/message/
    Body: {"message": "...", "sessionId": "<uuid>|null", "page": "/products/x", "cart": [{productId, variant, quantity}]}
    """

    def post(self, request):
        if not is_configured():
            return Response({'error': 'not_configured', 'contact': _contact_fallback()},
                            status=status.HTTP_503_SERVICE_UNAVAILABLE)

        text = str(request.data.get('message', '')).strip()
        if not text:
            return Response({'error': 'Message is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if len(text) > MAX_MESSAGE_CHARS:
            return Response({'error': f'Please keep messages under {MAX_MESSAGE_CHARS} characters.'},
                            status=status.HTTP_400_BAD_REQUEST)

        ip = _client_ip(request)
        limit, window = settings.CHATBOT_RATE_LIMIT_MESSAGES, settings.CHATBOT_RATE_LIMIT_WINDOW
        if _rate_limited(f'ip:{ip}', limit, window):
            return Response({'error': 'You are sending messages too quickly. Please wait a minute.'},
                            status=status.HTTP_429_TOO_MANY_REQUESTS)

        user = request.user if request.user.is_authenticated else None
        session = _session_for(request, request.data.get('sessionId'))
        if session is None:
            session = ChatSession.objects.create(user=user, ip_address=ip,
                                                 user_agent=request.META.get('HTTP_USER_AGENT', '')[:255])
        elif user and not session.user_id:
            session.user = user  # guest logged in mid-conversation
            session.save(update_fields=['user'])

        if _rate_limited(f'session:{session.id}', settings.CHATBOT_SESSION_DAILY_LIMIT, 60 * 60 * 24):
            return Response({'error': 'This conversation has reached its daily limit. Please contact our team.',
                             'contact': _contact_fallback()}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        page = str(request.data.get('page', ''))[:255]
        cart = request.data.get('cart') or []
        cart = [c for c in cart if isinstance(c, dict)][:50] if isinstance(cart, list) else []

        ChatMessage.objects.create(session=session, role=ChatMessage.ROLE_USER, content=text, page_path=page)
        ctx = ChatContext(session=session, user=user, page_path=page, cart_snapshot=cart)

        started = time.monotonic()
        try:
            reply, tool_events = run_turn(ctx, text)
            is_error = False
        except AssistantError:
            reply = ("Sorry — I'm having trouble right now. Please try again in a moment, or reach our team "
                     'directly using the contact options below.')
            tool_events, is_error = [], True
            ctx.actions.append({'type': 'handoff', **_contact_fallback()})

        assistant = ChatMessage.objects.create(
            session=session, role=ChatMessage.ROLE_ASSISTANT, content=reply, page_path=page,
            tool_events=tool_events, cards=ctx.cards, actions=ctx.actions, is_error=is_error,
            latency_ms=int((time.monotonic() - started) * 1000),
        )
        session.save(update_fields=['last_activity'])
        return Response({'sessionId': str(session.id), 'message': _serialize(assistant)},
                        status=status.HTTP_200_OK)


class ChatHistoryView(ChatAPIView):
    """GET /api/chatbot/history/?sessionId=<uuid>"""

    def get(self, request):
        session = _session_for(request, request.query_params.get('sessionId'))
        if not session:
            return Response({'sessionId': None, 'messages': []})
        messages = list(session.messages.order_by('-created_at', '-id')[:50])
        messages.reverse()
        return Response({'sessionId': str(session.id), 'messages': [_serialize(m) for m in messages]})


class ChatFeedbackView(ChatAPIView):
    """POST /api/chatbot/feedback/  Body: {"sessionId", "messageId", "rating": 1|-1, "comment"}"""

    def post(self, request):
        session = _session_for(request, request.data.get('sessionId'))
        if not session:
            return Response({'error': 'Conversation not found.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            rating = int(request.data.get('rating'))
            message = session.messages.get(id=int(request.data.get('messageId')), role=ChatMessage.ROLE_ASSISTANT)
        except (TypeError, ValueError, ChatMessage.DoesNotExist):
            return Response({'error': 'Message not found.'}, status=status.HTTP_404_NOT_FOUND)
        if rating not in (1, -1):
            return Response({'error': 'rating must be 1 or -1'}, status=status.HTTP_400_BAD_REQUEST)
        message.rating = rating
        message.rating_comment = str(request.data.get('comment', ''))[:500]
        message.save(update_fields=['rating', 'rating_comment'])
        return Response({'status': 'ok'})
