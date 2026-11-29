"""Per-request state shared by every tool in one assistant turn."""
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from django.conf import settings
from django.utils import timezone


@dataclass
class ChatContext:
    session: Any                     # ChatSession
    user: Any = None                 # authenticated User or None
    page_path: str = ''
    cart_snapshot: list = field(default_factory=list)   # [{productId, variant, quantity}] from the browser
    cards: list = field(default_factory=list)           # product cards to render under the reply
    actions: list = field(default_factory=list)         # client actions (add_to_cart, handoff, ...)

    @property
    def is_authenticated(self) -> bool:
        return bool(self.user and self.user.is_authenticated)

    @property
    def is_staff(self) -> bool:
        return self.is_authenticated and bool(self.user.is_staff)

    def add_card(self, card: dict) -> None:
        if card and all(c.get('id') != card.get('id') for c in self.cards) and len(self.cards) < 8:
            self.cards.append(card)

    def add_action(self, action: dict) -> None:
        self.actions.append(action)

    # --- session scratch state (persisted on the ChatSession) ---------------
    def verified_order_ids(self) -> set[int]:
        return set(self.session.metadata.get('verified_orders', []))

    def mark_order_verified(self, order_id: int) -> None:
        ids = self.verified_order_ids() | {order_id}
        self.session.metadata['verified_orders'] = sorted(ids)
        self.session.save(update_fields=['metadata'])

    def bump_counter(self, name: str) -> int:
        value = int(self.session.metadata.get(name, 0)) + 1
        self.session.metadata[name] = value
        self.session.save(update_fields=['metadata'])
        return value


# --- helpers ----------------------------------------------------------------

def store_tz() -> ZoneInfo:
    return ZoneInfo(settings.STORE_TIMEZONE)


def local_now() -> datetime:
    return timezone.now().astimezone(store_tz())


def fmt_dt(dt: datetime | None) -> str | None:
    if not dt:
        return None
    return dt.astimezone(store_tz()).strftime('%d %b %Y, %I:%M %p IST')


def add_working_days(start: datetime, days: int) -> datetime:
    current = start
    added = 0
    while added < days:
        current += timedelta(days=1)
        if current.weekday() < 5:  # Mon–Fri
            added += 1
    return current


def within_support_hours(now: datetime | None = None) -> bool:
    now = now or local_now()
    return now.weekday() < 5 and settings.STORE_SUPPORT_START_HOUR <= now.hour < settings.STORE_SUPPORT_END_HOUR


def to_json(data: Any) -> str:
    """Tool results are returned to the model as compact JSON."""
    return json.dumps(data, default=str, ensure_ascii=False)
