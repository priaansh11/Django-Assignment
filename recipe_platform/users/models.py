from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model supporting two roles:
    - customer: Can view and rate recipes.
    - seller:   Can create, update, and delete recipes.
    """
    USER_TYPE_CHOICES = (
        ('customer', 'Customer'),
        ('seller', 'Seller'),
    )

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES,
        help_text='Designates whether this user is a Customer or Seller.'
    )
    email = models.EmailField(
        unique=True,
        help_text='Required. Used for daily notification emails.'
    )

    REQUIRED_FIELDS = ['email', 'user_type']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['user_type']),
            models.Index(fields=['email']),
        ]

    def __str__(self):
        return f'{self.username} ({self.user_type})'

    @property
    def is_seller(self):
        return self.user_type == 'seller'

    @property
    def is_customer(self):
        return self.user_type == 'customer'