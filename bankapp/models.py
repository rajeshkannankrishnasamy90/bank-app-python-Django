from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal, ROUND_HALF_UP
TWOPLACES = Decimal('0.01')

class Account(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='account')
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def deposit(self, amount: float):
        
        if isinstance(amount, Decimal):
            amt = amount
        elif isinstance(amount, (int, float, str)):
            # Convert str/int/float to Decimal via str to avoid binary float artifacts
            amt = Decimal(str(amount))
        else:
            raise TypeError("amount must be Decimal, int, float, or str representing a number.")

            # Round to two decimal places (banking convention)
        amt = amt.quantize(TWOPLACES, rounding=ROUND_HALF_UP)

        if amt <= Decimal('0.00'):
            raise ValueError("Deposit amount must be > 0")

        # Ensure self.balance is Decimal
        if not isinstance(self.balance, Decimal):
            self.balance = Decimal(str(self.balance))

        self.balance = (self.balance + amt).quantize(TWOPLACES, rounding=ROUND_HALF_UP)
        self.save(update_fields=["balance"])


    def withdraw(self, amount: float):
        # Normalize amount to Decimal
        if isinstance(amount, Decimal):
            amt = amount
        elif isinstance(amount, (int, float, str)):
            amt = Decimal(str(amount))
        else:
            raise TypeError("amount must be Decimal, int, float, or str representing a number.")

        amt = amt.quantize(TWOPLACES, rounding=ROUND_HALF_UP)

        if amt <= Decimal('0.00'):
            raise ValueError('Withdraw amount must be > 0')

        # Ensure self.balance is Decimal
        if not isinstance(self.balance, Decimal):
            self.balance = Decimal(str(self.balance))

        if amt > self.balance:
            raise ValueError('Insufficient balance')

        self.balance = (self.balance - amt).quantize(TWOPLACES, rounding=ROUND_HALF_UP)
        self.save(update_fields=["balance"])


class Transaction(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE, related_name='transactions')
    timestamp = models.DateTimeField(auto_now_add=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.CharField(max_length=20)  # 'deposit' or 'withdraw'
    balance_after = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ['-timestamp']
