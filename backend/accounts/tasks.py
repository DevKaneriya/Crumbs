import logging
from zoneinfo import ZoneInfo

from celery import shared_task
from django.conf import settings
from django.utils import timezone

from .emails import send_email

logger = logging.getLogger(__name__)


def _expires_in() -> str:
    seconds = int(getattr(settings, 'PASSWORD_RESET_TIMEOUT', 3600))
    if seconds % 86400 == 0:
        days = seconds // 86400
        return f'{days} day' + ('s' if days != 1 else '')
    if seconds >= 3600:
        hours = round(seconds / 3600)
        return f'{hours} hour' + ('s' if hours != 1 else '')
    return f'{max(1, seconds // 60)} minutes'


def _describe_device(user_agent: str) -> str:
    """A friendly 'Chrome on Windows' style label from the User-Agent header."""
    ua = (user_agent or '').lower()
    if not ua:
        return ''
    browser = next((name for key, name in (
        ('edg/', 'Edge'), ('opr/', 'Opera'), ('samsungbrowser', 'Samsung Internet'), ('firefox', 'Firefox'),
        ('crios', 'Chrome'), ('chrome', 'Chrome'), ('safari', 'Safari'),
    ) if key in ua), 'A browser')
    system = next((name for key, name in (
        ('iphone', 'iPhone'), ('ipad', 'iPad'), ('android', 'Android'), ('windows', 'Windows'),
        ('mac os', 'macOS'), ('cros', 'ChromeOS'), ('linux', 'Linux'),
    ) if key in ua), '')
    return f'{browser} on {system}' if system else browser


def _retry(task, exc, what, recipient):
    logger.error('%s email failed for %s: %s', what, recipient, exc)
    try:
        raise task.retry(exc=exc)
    except task.MaxRetriesExceededError:
        logger.error('Max retries exceeded for %s email to %s', what, recipient)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_password_reset_email_task(self, recipient, name, reset_url):
    """Sends a password reset email. Retries up to 3 times on failure."""
    try:
        send_email(recipient, 'Reset your Crumbs password', 'password_reset', {
            'name': name or 'there',
            'reset_url': reset_url,
            'expires_in': _expires_in(),
        })
    except Exception as exc:
        _retry(self, exc, 'Password reset', recipient)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_registration_success_email_task(self, recipient, name):
    """Sends a welcome email after registration. Retries up to 3 times on failure."""
    base = (settings.FRONTEND_URL or '').rstrip('/')
    try:
        send_email(recipient, f'Welcome to Crumbs, {name or "friend"}!', 'welcome', {
            'name': name or 'there',
            'shop_url': f'{base}/collections',
        })
    except Exception as exc:
        _retry(self, exc, 'Welcome', recipient)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_login_success_email_task(self, recipient, name, user_agent=''):
    """Sends a new sign-in security notice. Retries up to 3 times on failure."""
    base = (settings.FRONTEND_URL or '').rstrip('/')
    when = timezone.now().astimezone(ZoneInfo('Asia/Kolkata')).strftime('%d %b %Y, %I:%M %p') + ' IST'
    try:
        send_email(recipient, 'New sign-in to your Crumbs account', 'login_alert', {
            'name': name or 'there',
            'when': when,
            'device': _describe_device(user_agent),
            'reset_url': f'{base}/account/forgot-password',
        })
    except Exception as exc:
        _retry(self, exc, 'Login notification', recipient)
