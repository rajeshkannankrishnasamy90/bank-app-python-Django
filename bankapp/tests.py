from django.test import TestCase, Client
from django.contrib.auth.models import User
from .models import Account
from finance_tools import calculate_emi, calculate_sip, calculate_fd


class AuthAndAccountTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_register_and_login(self):
        resp = self.client.post('/register/', {'username': 'alice', 'email': 'a@a.com', 'password1': 'complexpass123', 'password2': 'complexpass123'})
        self.assertEqual(resp.status_code, 302)
        user = User.objects.get(username='alice')
        self.assertIsNotNone(user.account)

        # login
        resp = self.client.post('/login/', {'username': 'alice', 'password': 'complexpass123'})
        self.assertEqual(resp.status_code, 302)

    def test_deposit_withdraw(self):
        user = User.objects.create_user('bob', password='pwd12345')
        acct = Account.objects.create(user=user, balance=100.00)
        acct.deposit(50)
        self.assertEqual(float(acct.balance), 150.00)
        acct.withdraw(25)
        self.assertEqual(float(acct.balance), 125.00)


class FinanceToolsUnitTests(TestCase):
    def test_emi(self):
        res = calculate_emi(100000, 8, 12)
        self.assertIn('emi', res)

    def test_sip(self):
        res = calculate_sip(1000, 12, 12)
        self.assertIn('future_value', res)

    def test_fd(self):
        res = calculate_fd(10000, 5, 1)
        self.assertIn('maturity_value', res)
