from django.test import TestCase
from rest_framework.test import APIClient
from accounts.models import User
from .models import Category, Ticket


class TicketAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user('admin', 'admin@test.com', 'pass', role=User.Role.ADMIN)
        self.support = User.objects.create_user('support', 'sup@test.com', 'pass', role=User.Role.SUPPORT)
        self.user = User.objects.create_user('user1', 'u@test.com', 'pass', role=User.Role.USER)
        self.cat = Category.objects.create(name='Bug', created_by=self.admin)

    def test_user_can_create_ticket(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.post('/api/tickets/', {
            'title': 'Test',
            'description': 'Desc',
            'priority': 'Medium',
        }, format='json')
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(Ticket.objects.count(), 1)
        self.assertEqual(Ticket.objects.first().created_by, self.user)

    def test_user_sees_only_own_tickets(self):
        Ticket.objects.create(title='Mine', description='x', created_by=self.user)
        Ticket.objects.create(title='Other', description='x', created_by=self.admin)
        self.client.force_authenticate(user=self.user)
        resp = self.client.get('/api/tickets/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()['results']), 1)
        self.assertEqual(resp.json()['results'][0]['title'], 'Mine')

    def test_support_sees_only_assigned(self):
        t = Ticket.objects.create(title='Assigned', description='x', created_by=self.user, assigned_to=self.support)
        Ticket.objects.create(title='Unassigned', description='x', created_by=self.user)
        self.client.force_authenticate(user=self.support)
        resp = self.client.get('/api/tickets/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()['results']), 1)
        self.assertEqual(resp.json()['results'][0]['title'], 'Assigned')

    def test_admin_sees_all_tickets(self):
        Ticket.objects.create(title='T1', description='x', created_by=self.user)
        Ticket.objects.create(title='T2', description='x', created_by=self.support)
        self.client.force_authenticate(user=self.admin)
        resp = self.client.get('/api/tickets/')
        self.assertEqual(resp.status_code, 200)
        self.assertGreaterEqual(len(resp.json()['results']), 2)


class CategoryAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user('admin', 'admin@test.com', 'pass', role=User.Role.ADMIN)
        self.user = User.objects.create_user('user1', 'u@test.com', 'pass', role=User.Role.USER)

    def test_only_admin_can_list_categories(self):
        self.client.force_authenticate(user=self.user)
        resp = self.client.get('/api/categories/')
        self.assertEqual(resp.status_code, 403)
        self.client.force_authenticate(user=self.admin)
        resp = self.client.get('/api/categories/')
        self.assertEqual(resp.status_code, 200)
