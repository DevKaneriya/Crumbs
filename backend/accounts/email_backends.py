"""
Send Django emails through Brevo's HTTPS API.

Render's free web services block the SMTP ports (25, 465, 587), so Gmail SMTP
cannot work there. This backend goes over port 443 instead.
"""
from email.utils import parseaddr

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

API_URL = 'https://api.brevo.com/v3/smtp/email'


def _address(value: str) -> dict:
    name, email = parseaddr(value)
    return {'email': email, 'name': name} if name else {'email': email}


class BrevoEmailBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        sent = 0
        for message in email_messages:
            try:
                self._send(message)
                sent += 1
            except Exception:
                if not self.fail_silently:
                    raise
        return sent

    def _send(self, message):
        payload = {
            'sender': _address(message.from_email),
            'to': [_address(a) for a in message.to],
            'subject': message.subject,
            'textContent': message.body,
        }
        if message.cc:
            payload['cc'] = [_address(a) for a in message.cc]
        if message.bcc:
            payload['bcc'] = [_address(a) for a in message.bcc]
        if message.reply_to:
            payload['replyTo'] = _address(message.reply_to[0])
        for content, mimetype in getattr(message, 'alternatives', []):
            if mimetype == 'text/html':
                payload['htmlContent'] = content

        response = requests.post(
            API_URL,
            json=payload,
            headers={'api-key': settings.BREVO_API_KEY},
            timeout=settings.EMAIL_TIMEOUT,
        )
        if response.status_code >= 300:
            raise RuntimeError(f'Brevo rejected the email ({response.status_code}): {response.text[:300]}')
