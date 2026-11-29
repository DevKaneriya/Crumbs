"""Read-only store-owner tools. Only bound for staff users (is_staff) — never for customers."""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Count, DecimalField, F, Q, Sum
from django.utils import timezone
from langchain.tools import tool

from catalog.models import ProductVariant
from orders.models import Order, OrderItem

from ..context import ChatContext, fmt_dt, to_json
from ..models import ChatMessage, ChatSession, KnowledgeGap, Lead, SupportTicket

User = get_user_model()


def _f(value) -> float:
    return float(value or 0)


def build_admin_tools(ctx: ChatContext) -> list:
    if not ctx.is_staff:
        return []

    @tool(parse_docstring=True)
    def admin_sales_summary(days: int = 30) -> str:
        """Store performance for the last N days: orders, revenue (excluding cancelled), average order value, breakdown by status and payment method, and comparison with the previous period.

        Args:
            days: Look-back window in days (1 = today so far).
        """
        days = max(1, min(int(days or 30), 365))
        now = timezone.now()
        start, prev_start = now - timedelta(days=days), now - timedelta(days=2 * days)

        def stats(qs):
            valid = qs.exclude(status='Cancelled')
            agg = valid.aggregate(orders=Count('id'), revenue=Sum('total_amount'))
            return {'orders': agg['orders'], 'revenue': _f(agg['revenue']),
                    'avg_order_value': round(_f(agg['revenue']) / agg['orders'], 2) if agg['orders'] else 0,
                    'cancelled': qs.filter(status='Cancelled').count()}

        current_qs = Order.objects.filter(created_at__gte=start)
        return to_json({
            'period_days': days,
            'current': stats(current_qs),
            'previous_period': stats(Order.objects.filter(created_at__gte=prev_start, created_at__lt=start)),
            'by_status': dict(current_qs.values_list('status').annotate(n=Count('id'))),
            'by_payment_method': dict(current_qs.values_list('payment_method').annotate(n=Count('id'))),
            'new_customers': User.objects.filter(is_staff=False, date_joined__gte=start).count(),
        })

    @tool(parse_docstring=True)
    def admin_list_orders(status: str = '', payment_method: str = '', older_than_hours: int = 0,
                          limit: int = 15) -> str:
        """List orders filtered by status / payment method / age, e.g. "Pending COD orders older than 48 hours".

        Args:
            status: Pending, Paid, Shipped, Delivered or Cancelled (empty = any).
            payment_method: COD, Card, UPI, NetBanking or Wallet (empty = any).
            older_than_hours: Only orders placed more than this many hours ago (0 = any age).
            limit: Maximum rows (1-50).
        """
        qs = Order.objects.select_related('user').order_by('-created_at')
        if status:
            qs = qs.filter(status__iexact=status)
        if payment_method:
            qs = qs.filter(payment_method__iexact=payment_method)
        if older_than_hours:
            qs = qs.filter(created_at__lte=timezone.now() - timedelta(hours=int(older_than_hours)))
        total = qs.count()
        rows = [{'order_id': o.id, 'placed_at': fmt_dt(o.created_at), 'status': o.status,
                 'payment': o.payment_method, 'total': _f(o.total_amount), 'customer': o.full_name,
                 'city': o.city, 'admin_url': '/admin'}
                for o in qs[:max(1, min(int(limit or 15), 50))]]
        return to_json({'total_matching': total, 'orders': rows})

    @tool
    def admin_stock_report() -> str:
        """Out-of-stock pack sizes, and products with no pack in stock at all."""
        out = ProductVariant.objects.filter(in_stock=False).select_related('product').order_by('product__name')
        fully_out = {v.product.name for v in out} - set(
            ProductVariant.objects.filter(in_stock=True).values_list('product__name', flat=True))
        return to_json({
            'out_of_stock_variants': [{'product': v.product.name, 'weight': v.weight} for v in out],
            'products_completely_out_of_stock': sorted(fully_out),
            'manage_at': '/admin (Stock tab)',
        })

    @tool(parse_docstring=True)
    def admin_top_products(days: int = 30, limit: int = 10) -> str:
        """Best-selling products by units and revenue in the last N days (cancelled orders excluded).

        Args:
            days: Look-back window in days.
            limit: Number of products (1-25).
        """
        start = timezone.now() - timedelta(days=max(1, int(days or 30)))
        rows = (OrderItem.objects.filter(order__created_at__gte=start).exclude(order__status='Cancelled')
                .values('product_name')
                .annotate(units=Sum('quantity'), orders=Count('order', distinct=True),
                          revenue=Sum(F('price_at_purchase') * F('quantity'),
                                      output_field=DecimalField(max_digits=12, decimal_places=2)))
                .order_by('-units')[:max(1, min(int(limit or 10), 25))])
        result = [{**r, 'revenue': _f(r['revenue'])} for r in rows]
        return to_json({'days': days, 'top_products': result})

    @tool(parse_docstring=True)
    def admin_customer_insights(limit: int = 10) -> str:
        """Top customers by spend, repeat-customer rate and customers who have never ordered.

        Args:
            limit: Number of top customers (1-25).
        """
        valid = Order.objects.exclude(status='Cancelled')
        top = (valid.values('user__email', 'user__first_name', 'user__last_name')
               .annotate(orders=Count('id'), spent=Sum('total_amount')).order_by('-spent')
               [:max(1, min(int(limit or 10), 25))])
        per_customer = valid.values('user').annotate(n=Count('id'))
        buyers = per_customer.count()
        repeat = per_customer.filter(n__gt=1).count()
        return to_json({
            'top_customers': [{'email': t['user__email'],
                               'name': f"{t['user__first_name']} {t['user__last_name']}".strip(),
                               'orders': t['orders'], 'spent': _f(t['spent'])} for t in top],
            'customers_with_orders': buyers,
            'repeat_customer_rate_percent': round(100 * repeat / buyers, 1) if buyers else 0,
            'registered_never_ordered': User.objects.filter(is_staff=False).exclude(
                id__in=Order.objects.values('user')).count(),
        })

    @tool(parse_docstring=True)
    def admin_open_requests(limit: int = 20) -> str:
        """Open support requests ("talk to a human" handoffs) and new bulk-order leads captured by the assistant.

        Args:
            limit: Maximum rows of each type.
        """
        limit = max(1, min(int(limit or 20), 50))
        tickets = SupportTicket.objects.filter(status__in=['open', 'in_progress']).select_related('order')[:limit]
        leads = Lead.objects.filter(status='new')[:limit]
        return to_json({
            'support_requests': [{'reference': t.reference, 'kind': t.kind, 'status': t.status,
                                  'order_id': t.order_id, 'subject': t.subject, 'customer': t.contact_name,
                                  'phone': t.contact_phone, 'created': fmt_dt(t.created_at)} for t in tickets],
            'new_leads': [{'reference': l.reference, 'name': l.name, 'phone': l.phone, 'email': l.email,
                           'occasion': l.occasion, 'quantity': l.quantity, 'created': fmt_dt(l.created_at)}
                          for l in leads],
            'manage_at': 'Django admin → Chatbot',
        })

    @tool(parse_docstring=True)
    def admin_chatbot_insights(days: int = 7) -> str:
        """How the assistant is doing: conversations, ratings, and the questions it could not answer.

        Args:
            days: Look-back window in days.
        """
        start = timezone.now() - timedelta(days=max(1, int(days or 7)))
        msgs = ChatMessage.objects.filter(created_at__gte=start)
        return to_json({
            'conversations': ChatSession.objects.filter(created_at__gte=start).count(),
            'customer_messages': msgs.filter(role='user').count(),
            'helpful_ratings': msgs.filter(rating=1).count(),
            'unhelpful_ratings': msgs.filter(rating=-1).count(),
            'errors': msgs.filter(is_error=True).count(),
            'unanswered_questions': list(KnowledgeGap.objects.filter(created_at__gte=start, resolved=False)
                                         .values_list('question', flat=True)[:20]),
            'leads_captured': Lead.objects.filter(created_at__gte=start).count(),
            'support_requests': dict(SupportTicket.objects.filter(created_at__gte=start)
                                     .values_list('kind').annotate(n=Count('id'))),
            'pending_cod_older_48h': Order.objects.filter(
                Q(status='Pending') & Q(payment_method='COD'),
                created_at__lte=timezone.now() - timedelta(hours=48)).count(),
        })

    return [admin_sales_summary, admin_list_orders, admin_stock_report, admin_top_products,
            admin_customer_insights, admin_open_requests, admin_chatbot_insights]
