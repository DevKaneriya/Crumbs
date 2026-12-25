from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Order, OrderItem

User = get_user_model()


class AdminStatsTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user('owner', 'owner@example.com', 'x', is_staff=True)
        self.asha = User.objects.create_user('asha', 'asha@example.com', 'x')
        self.ravi = User.objects.create_user('ravi', 'ravi@example.com', 'x')
        self.order(self.asha, 300, 'Delivered', 'UPI', city='Surat ')
        self.order(self.asha, 100, 'Pending', 'COD', city='surat')
        self.order(self.ravi, 500, 'Pending', 'UPI')            # never finished paying
        self.order(self.ravi, 700, 'Cancelled', 'COD')
        self.order(self.ravi, 200, 'Paid', 'Card', days_ago=10)  # the week before
        self.client = APIClient()
        self.client.force_authenticate(self.owner)

    def order(self, user, total, status, method, city='Rajkot', days_ago=0):
        o = Order.objects.create(
            user=user, full_name=user.username, phone='9000000000', address_line='1 Road', city=city,
            state='Gujarat', pincode='360001', total_amount=Decimal(total), status=status, payment_method=method)
        OrderItem.objects.create(order=o, product_name='Rose', variant_weight='85gm', quantity=2, price_at_purchase=Decimal(total) / 2)
        Order.objects.filter(pk=o.pk).update(created_at=timezone.now() - timedelta(days=days_ago))
        return o

    def stats(self, query=''):
        response = self.client.get('/api/orders/admin/stats/' + query)
        self.assertEqual(response.status_code, 200)
        return response.json()

    def test_sales_leave_out_cancelled_and_unpaid(self):
        s = self.stats()
        now = s['period']['current']
        self.assertEqual((now['sales'], now['orders'], now['average']), (400, 2, 200))
        self.assertEqual(s['period']['previous']['sales'], 200)
        self.assertEqual(s['today']['orders'], 2)
        self.assertEqual(s['to_ship'], 2)
        self.assertEqual(s['unpaid_online'], {'orders': 1, 'value': 500})
        self.assertEqual((s['buyers'], s['repeat_buyers']), (2, 1))

    def test_period_parts_add_up(self):
        for days in (7, 30, 90):
            p = self.stats(f'?days={days}')['period']
            self.assertEqual(len(p['daily']), days)
            for total in (sum(d['revenue'] for d in p['daily']), sum(c['sales'] for c in p['cities']),
                          sum(m['sales'] for m in p['payments']), sum(t['revenue'] for t in p['top_products'])):
                self.assertEqual(total, p['current']['sales'])
        self.assertEqual(self.stats()['period']['cities'][0], {'city': 'Surat', 'orders': 2, 'sales': 400})
        self.assertEqual(self.stats('?days=abc')['period']['days'], 7)

    def test_queues(self):
        for queue, count in (('to_ship', 2), ('unpaid_online', 1), ('', 5)):
            self.assertEqual(len(self.client.get(f'/api/orders/admin/?queue={queue}').json()), count)

    def test_customer_spend(self):
        rows = {c['email']: c for c in self.client.get('/api/orders/admin/customers/').json()}
        self.assertEqual((rows['ravi@example.com']['total_spent'], rows['ravi@example.com']['total_orders']), (200, 3))
        self.assertEqual(rows['asha@example.com']['average_order'], 200)

    def test_only_staff(self):
        self.client.force_authenticate(self.asha)
        self.assertEqual(self.client.get('/api/orders/admin/stats/').status_code, 403)
