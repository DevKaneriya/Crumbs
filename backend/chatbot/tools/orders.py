"""Order tracking tools for customers."""
import re

from langchain.tools import tool

from orders.models import Order

from ..context import ChatContext, add_working_days, fmt_dt, to_json

MAX_PHONE_LOOKUPS = 5


def _digits(phone: str) -> str:
    return re.sub(r'\D', '', phone or '')[-10:]


def delivered_at(order: Order):
    entry = order.status_history.filter(new_status='Delivered').order_by('-changed_at').first()
    if entry:
        return entry.changed_at
    return order.updated_at if order.status == 'Delivered' else None


def order_summary(order: Order, include_customer: bool = False) -> dict:
    items = [{'product': i.product_name, 'weight': i.variant_weight, 'quantity': i.quantity,
              'price': float(i.price_at_purchase)} for i in order.items.all()]
    history = [{'from': h.old_status, 'to': h.new_status, 'at': fmt_dt(h.changed_at)}
               for h in order.status_history.all().order_by('changed_at')]
    data = {
        'order_id': order.id,
        'placed_at': fmt_dt(order.created_at),
        'status': order.status,
        'payment_method': order.get_payment_method_display(),
        'total_amount': float(order.total_amount),
        'items': items,
        'status_history': history,
        'ship_to_city': order.city,
    }
    if order.status in ('Pending', 'Paid'):
        dispatch_by = add_working_days(order.created_at, 2)
        data['estimate'] = {
            'expected_dispatch_by': fmt_dt(dispatch_by),
            'expected_delivery_between': [fmt_dt(add_working_days(dispatch_by, 5)),
                                          fmt_dt(add_working_days(dispatch_by, 7))],
            'note': 'Estimate based on our policy (dispatch within 2 working days, delivery 5–7 working days '
                    'after dispatch). Tracking number is emailed/SMSed once shipped.',
        }
    elif order.status == 'Shipped':
        shipped = order.status_history.filter(new_status='Shipped').order_by('-changed_at').first()
        if shipped:
            data['estimate'] = {
                'expected_delivery_between': [fmt_dt(add_working_days(shipped.changed_at, 5)),
                                              fmt_dt(add_working_days(shipped.changed_at, 7))],
                'note': 'Tracking number was sent to the registered email/phone when the order shipped.',
            }
    elif order.status == 'Delivered':
        data['delivered_at'] = fmt_dt(delivered_at(order))
    if include_customer:
        data['customer'] = {
            'name': order.full_name, 'phone': order.phone, 'email': order.user.email,
            'address': f'{order.address_line}, {order.city}, {order.state} - {order.pincode}',
        }
    return data


def build_order_tools(ctx: ChatContext) -> list:

    def accessible_order(order_id) -> Order | None:
        """Orders the current chat may see: own orders, phone-verified orders, or any order for staff."""
        try:
            order = (Order.objects.select_related('user').prefetch_related('items', 'status_history')
                     .get(id=int(order_id)))
        except (Order.DoesNotExist, TypeError, ValueError):
            return None
        if ctx.is_staff or order.id in ctx.verified_order_ids():
            return order
        if ctx.is_authenticated and order.user_id == ctx.user.id:
            return order
        return None

    def not_found(order_id):
        hint = ('If the customer is logged out, ask them to log in, or use find_order_with_phone with the '
                'phone number used at checkout.') if not ctx.is_authenticated else \
            'Check the order number; only orders placed from this account can be viewed.'
        return to_json({'error': f'Order #{order_id} was not found for this customer.', 'hint': hint})

    @tool(parse_docstring=True)
    def get_my_orders(limit: int = 5) -> str:
        """List the logged-in customer's recent orders with status. Requires the customer to be logged in.

        Args:
            limit: Number of recent orders (1-10).
        """
        if not ctx.is_authenticated:
            ctx.add_action({'type': 'login_prompt', 'url': '/account/login'})
            return to_json({'error': 'login_required',
                            'hint': 'Ask the customer to log in, or offer find_order_with_phone.'})
        orders = (Order.objects.filter(user=ctx.user).prefetch_related('items', 'status_history')
                  .order_by('-created_at')[:max(1, min(int(limit or 5), 10))])
        if not orders:
            return to_json({'orders': [], 'note': 'This account has no orders yet.'})
        return to_json({'orders': [order_summary(o) for o in orders]})

    @tool(parse_docstring=True)
    def get_order_details(order_id: int) -> str:
        """Full status of one order: items, payment, status timeline and delivery estimate.

        Args:
            order_id: The order number, e.g. 42 (customers may write "#42").
        """
        order = accessible_order(order_id)
        if not order:
            return not_found(order_id)
        return to_json(order_summary(order, include_customer=ctx.is_staff))

    @tool(parse_docstring=True)
    def find_order_with_phone(order_id: int, phone: str) -> str:
        """Look up an order for a customer who is not logged in, verified by the phone number used at checkout.

        Args:
            order_id: The order number.
            phone: Phone number given at checkout.
        """
        if ctx.bump_counter('phone_lookups') > MAX_PHONE_LOOKUPS:
            return to_json({'error': 'Too many lookup attempts in this chat. Please log in or contact support.'})
        try:
            order = (Order.objects.prefetch_related('items', 'status_history').get(id=int(order_id)))
        except (Order.DoesNotExist, TypeError, ValueError):
            order = None
        if not order or not _digits(phone) or _digits(order.phone) != _digits(phone):
            return to_json({'error': 'No order matches that order number and phone number.'})
        ctx.mark_order_verified(order.id)
        return to_json(order_summary(order))

    return [get_my_orders, get_order_details, find_order_with_phone]
