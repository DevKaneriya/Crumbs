"""Help-center search, human handoff, bulk/custom-order leads and knowledge-gap logging."""
import re
from urllib.parse import quote

from langchain.tools import tool

from kb.models import FAQ, PolicyPage, PolicySection, StoreInfo, strip_tags

from ..context import ChatContext, local_now, to_json, within_support_hours
from ..models import KnowledgeGap, Lead, SupportTicket
from ..tasks import notify_store_team


def _words(text: str) -> list[str]:
    return [w for w in re.split(r'[^a-z0-9]+', (text or '').lower()) if len(w) > 2]


def build_support_tools(ctx: ChatContext) -> list:

    @tool(parse_docstring=True)
    def search_help_center(query: str) -> str:
        """Search store policies and FAQs (shipping, delivery, returns, refunds, cancellation, payments, terms, privacy, bulk orders, contact).

        Args:
            query: The customer's question in a few words, e.g. "refund time", "cash on delivery".
        """
        terms = set(_words(query))
        if not terms:
            return to_json({'results': []})
        results = []
        for s in PolicySection.objects.filter(page__is_published=True).select_related('page'):
            text = s.to_plain_text()
            hay = f'{s.heading} {s.keywords} {text}'.lower()
            score = sum(3 if t in f'{s.heading} {s.keywords}'.lower() else 1 for t in terms if t in hay)
            if score and text:
                anchor = f'#{s.anchor}' if s.anchor else ''
                results.append((score, {'source': s.page.title, 'url': f'/{s.page.slug}{anchor}', 'text': text}))
        for f in FAQ.objects.filter(is_published=True).select_related('related_page'):
            hay = f'{f.question} {f.keywords} {f.answer}'.lower()
            score = sum(3 if t in f'{f.question} {f.keywords}'.lower() else 1 for t in terms if t in hay)
            if score:
                results.append((score, {'source': 'FAQ', 'question': f.question, 'text': strip_tags(f.answer),
                                        'url': f'/{f.related_page.slug}' if f.related_page else None}))
        results.sort(key=lambda r: -r[0])
        return to_json({'results': [r for _, r in results[:5]]})

    @tool(parse_docstring=True)
    def get_policy_page(slug: str) -> str:
        """Read a full policy page.

        Args:
            slug: One of "return-refund", "track-order", "customized-order", "terms", "privacy".
        """
        page = PolicyPage.objects.filter(slug=slug, is_published=True).prefetch_related('sections').first()
        if not page:
            return to_json({'error': 'Unknown page', 'available': list(
                PolicyPage.objects.filter(is_published=True).values_list('slug', flat=True))})
        return to_json({'url': f'/{page.slug}', 'text': page.to_plain_text()})

    @tool(parse_docstring=True)
    def escalate_to_human(summary: str, customer_name: str = '', phone: str = '', email: str = '') -> str:
        """Hand the conversation to the Crumbs team: logs a support request and gives the customer a WhatsApp link pre-filled with the summary.

        Use when the customer asks for a human, is upset, or the issue needs staff (payment problems, missing
        delivery, exceptions to policy, anything you cannot resolve).

        Args:
            summary: Short summary of the issue, including any order number.
            customer_name: Customer's name if known.
            phone: Customer's phone if they shared it.
            email: Customer's email if they shared it.
        """
        info = StoreInfo.as_dict()
        if ctx.is_authenticated:
            customer_name = customer_name or ctx.user.get_full_name()
            email = email or ctx.user.email
        ticket = SupportTicket.objects.create(
            kind=SupportTicket.KIND_HANDOFF, session=ctx.session,
            user=ctx.user if ctx.is_authenticated else None,
            subject=summary[:200], details=summary[:2000],
            contact_name=customer_name[:120], contact_phone=phone[:30], contact_email=email[:254],
        )
        wa_digits = re.sub(r'\D', '', info.get('phone_e164') or info.get('whatsapp', ''))
        wa_text = f'Hi Crumbs, my chat reference is {ticket.reference}. {summary}'[:500]
        whatsapp_url = f'https://wa.me/{wa_digits}?text={quote(wa_text)}' if wa_digits else None
        open_now = within_support_hours()
        notify_store_team(
            f'[Crumbs] Customer asked for help {ticket.reference}',
            f'{summary}\n\nName: {customer_name}\nPhone: {phone}\nEmail: {email}\n'
            f'Chat session: {ctx.session.id}',
        )
        ctx.add_action({'type': 'handoff', 'reference': ticket.reference, 'whatsappUrl': whatsapp_url,
                        'email': info.get('email'), 'phone': info.get('phone')})
        return to_json({
            'reference': ticket.reference,
            'team_available_now': open_now,
            'hours': f"{info.get('business_days', '')}, {info.get('business_hours', '')} (IST)",
            'current_time': local_now().strftime('%a %I:%M %p IST'),
            'contact': {'whatsapp': info.get('whatsapp'), 'phone': info.get('phone'), 'email': info.get('email')},
            'note': 'A WhatsApp button and contact details are shown to the customer under your reply.',
        })

    @tool(parse_docstring=True)
    def create_bulk_order_enquiry(name: str, phone: str = '', email: str = '', occasion: str = '',
                                  quantity: str = '', budget: str = '', event_date: str = '',
                                  products_of_interest: str = '', requirements: str = '') -> str:
        """Save a bulk / corporate / wedding / gift-hamper / customised-packaging enquiry for the sales team.

        Collect at least the name and a phone or email, plus occasion and approximate quantity, before calling.

        Args:
            name: Customer or company contact name.
            phone: Contact phone.
            email: Contact email.
            occasion: e.g. "wedding return gifts", "Diwali corporate gifting".
            quantity: Approximate number of packs or total weight.
            budget: Budget per pack or total, as the customer said it.
            event_date: When they need it.
            products_of_interest: Products or flavours they like.
            requirements: Packaging, branding, personalised notes, delivery city, anything else.
        """
        if ctx.is_authenticated:
            email = email or ctx.user.email
        if not name or not (phone or email):
            return to_json({'error': 'Need the customer name and a phone number or email first.'})
        lead = Lead.objects.create(
            session=ctx.session, user=ctx.user if ctx.is_authenticated else None,
            name=name[:120], phone=phone[:30], email=email[:254], occasion=occasion[:120],
            quantity=quantity[:120], budget=budget[:120], event_date=event_date[:60],
            products_of_interest=products_of_interest[:2000], requirements=requirements[:4000],
        )
        notify_store_team(
            f'[Crumbs] New bulk/custom order enquiry {lead.reference} — {occasion or "enquiry"}',
            f'Name: {name}\nPhone: {phone}\nEmail: {email}\nOccasion: {occasion}\nQuantity: {quantity}\n'
            f'Budget: {budget}\nNeeded by: {event_date}\nProducts: {products_of_interest}\n\n{requirements}',
        )
        return to_json({'status': 'saved', 'reference': lead.reference,
                        'next_steps': 'Our team will get back within 1–2 working days with options and pricing.'})

    @tool(parse_docstring=True)
    def log_unanswered_question(question: str, note: str = '') -> str:
        """Record a question you could not answer from the tools (missing info, product we don't sell, etc.) so the team can improve the store.

        Args:
            question: The customer's question.
            note: Why it could not be answered.
        """
        KnowledgeGap.objects.create(session=ctx.session, question=question[:2000], note=note[:255])
        return to_json({'status': 'logged'})

    return [search_help_center, get_policy_page, escalate_to_human, create_bulk_order_enquiry,
            log_unanswered_question]
