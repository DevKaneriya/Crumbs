"""
Branded transactional emails.

Every email is sent as multipart (plain text + HTML) from the same "Crumbs"
sender with a Reply-To the customer can actually answer. Plain-text-only mail,
mismatched From domains and missing Reply-To are common spam signals.
"""
import logging
from email.utils import parseaddr

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.html import strip_tags

logger = logging.getLogger(__name__)


def _store_info() -> dict:
    try:
        from kb.models import StoreInfo
        return StoreInfo.as_dict()
    except Exception:  # KB not migrated yet, DB unavailable, etc.
        return {}


def _frontend_url() -> str:
    return (settings.FRONTEND_URL or '').rstrip('/')


def _logo_url() -> str:
    """Email clients can only load images from public https URLs."""
    base = _frontend_url()
    return f'{base}/assets/crumbs-favicon/android-chrome-192x192.png' if base.startswith('https://') else ''


def build_email(to: str, subject: str, template: str, context: dict) -> EmailMultiAlternatives:
    """Render `emails/<template>.html` and `.txt` inside the shared layout."""
    info = _store_info()
    ctx = {
        'subject': subject,
        'site_url': _frontend_url(),
        'logo_url': _logo_url(),
        'store_email': info.get('email', ''),
        'store_phone': info.get('phone', ''),
        'store_address': info.get('address', ''),
        'company_name': info.get('company_name', 'Crumbs'),
        'year': timezone.now().year,
        **context,
    }
    html = render_to_string(f'emails/{template}.html', ctx)
    try:
        text = render_to_string(f'emails/{template}.txt', ctx)
    except Exception:
        text = strip_tags(html)

    reply_to = [ctx['store_email']] if ctx['store_email'] else []
    message = EmailMultiAlternatives(
        subject=subject,
        body=text.strip() + '\n',
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[to],
        reply_to=reply_to,
        headers={'X-Entity-Ref-ID': f'crumbs-{template}-{timezone.now().timestamp():.0f}'},
    )
    message.attach_alternative(html, 'text/html')
    return message


def send_email(to: str, subject: str, template: str, context: dict) -> None:
    """Build and send; raises on SMTP errors so Celery tasks can retry."""
    if not to or '@' not in parseaddr(to)[1]:
        logger.warning('Skipping email "%s": invalid recipient %r', subject, to)
        return
    build_email(to, subject, template, context).send(fail_silently=False)
    logger.info('Email "%s" sent to %s', subject, to)
