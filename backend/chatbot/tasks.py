import logging

from celery import shared_task
from django.conf import settings

logger = logging.getLogger('chatbot')


def _recipient() -> str:
    if settings.CHATBOT_NOTIFY_EMAIL:
        return settings.CHATBOT_NOTIFY_EMAIL
    from kb.models import StoreInfo
    return StoreInfo.objects.filter(key='email').values_list('value', flat=True).first() or ''


def _send(recipient: str, subject: str, body: str) -> None:
    """Branded HTML + plain-text email (shared layout with the customer emails)."""
    from accounts.emails import send_email
    base = (settings.FRONTEND_URL or '').rstrip('/')
    send_email(recipient, subject, 'team_notice', {
        'heading': subject.removeprefix('[Crumbs]').strip(),
        'body': body,
        'admin_url': f'{base}/admin' if base else '',
    })


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def notify_store_team_task(self, subject: str, body: str):
    recipient = _recipient()
    if not recipient:
        logger.warning('Chatbot notification skipped (no recipient): %s', subject)
        return
    try:
        _send(recipient, subject, body)
    except Exception as exc:  # network/SMTP errors
        logger.exception('Chatbot notification failed: %s', subject)
        raise self.retry(exc=exc)


def notify_store_team(subject: str, body: str) -> None:
    """Fire-and-forget email to the store team; never breaks the chat reply."""
    try:
        notify_store_team_task.delay(subject, body)
    except Exception:
        logger.exception('Could not queue chatbot notification, sending inline: %s', subject)
        try:
            recipient = _recipient()
            if recipient:
                _send(recipient, subject, body)
        except Exception:
            logger.exception('Inline chatbot notification failed: %s', subject)
