from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('provider', 'Service Provider'),
        ('customer', 'Customer'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=5000.00)
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"

    def is_admin_role(self):
        return self.role == 'admin'

    def is_provider(self):
        return self.role == 'provider'

    def is_customer(self):
        return self.role == 'customer'
