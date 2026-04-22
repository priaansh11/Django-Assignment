from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings


class Rating(models.Model):
    """
    A rating (1–5 stars) given by a Customer to a Recipe.
    A customer can rate each recipe only once (enforced by unique_together).
    """
    recipe = models.ForeignKey(
        'recipes.Recipe',
        on_delete=models.CASCADE,
        related_name='ratings',
        help_text='The recipe being rated.',
    )
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ratings',
        help_text='The customer who submitted the rating.',
    )
    score = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Rating score between 1 (worst) and 5 (best).',
    )
    review = models.TextField(
        blank=True,
        default='',
        help_text='Optional text review alongside the rating.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('recipe', 'customer')  # one rating per recipe per customer
        ordering = ['-created_at']
        verbose_name = 'Rating'
        verbose_name_plural = 'Ratings'
        indexes = [
            models.Index(fields=['recipe']),
            models.Index(fields=['customer']),
        ]

    def __str__(self):
        return f'{self.customer.username} rated "{self.recipe.name}" → {self.score}/5'
