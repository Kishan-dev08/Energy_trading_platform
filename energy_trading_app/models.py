from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    wallet_address = models.CharField(max_length=42, blank=True, null=True)
    energy_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_supplier = models.BooleanField(default=False)
    is_buyer = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {'Supplier' if self.is_supplier else 'Buyer'}"

class EnergyTrade(models.Model):
    TRADE_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    ENERGY_TYPE_CHOICES = [
        ('solar', 'Solar'),
        ('wind', 'Wind'),
        ('hydro', 'Hydro'),
        ('nuclear', 'Nuclear'),
        ('fossil', 'Fossil Fuel'),
    ]

    supplier = models.ForeignKey(User, on_delete=models.CASCADE, related_name='supplied_trades')
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bought_trades', null=True, blank=True)
    energy_type = models.CharField(max_length=20, choices=ENERGY_TYPE_CHOICES)
    energy_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    price_per_unit = models.DecimalField(max_digits=15, decimal_places=6, validators=[MinValueValidator(Decimal('0.000001'))])
    total_price = models.DecimalField(max_digits=15, decimal_places=6, validators=[MinValueValidator(Decimal('0.000001'))])
    status = models.CharField(max_length=20, choices=TRADE_STATUS_CHOICES, default='pending')
    transaction_hash = models.CharField(max_length=66, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.energy_type} - {self.energy_amount} units - ${self.total_price}"

    def save(self, *args, **kwargs):
        self.total_price = self.energy_amount * self.price_per_unit
        super().save(*args, **kwargs)

class EnergyTransaction(models.Model):
    TRANSACTION_TYPE_CHOICES = [
        ('buy', 'Buy'),
        ('sell', 'Sell'),
        ('transfer', 'Transfer'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    trade = models.ForeignKey(EnergyTrade, on_delete=models.CASCADE, null=True, blank=True)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    energy_amount = models.DecimalField(max_digits=10, decimal_places=2)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_hash = models.CharField(max_length=66, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.transaction_type} - {self.energy_amount} units"

class EnergyContract(models.Model):
    contract_address = models.CharField(max_length=42, unique=True)
    contract_name = models.CharField(max_length=100)
    contract_abi = models.JSONField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.contract_name} - {self.contract_address}"
