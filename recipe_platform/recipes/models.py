from django.db import models
from django.conf import settings


def recipe_image_upload_path(instance, filename):
    """Organize uploaded images into per-seller folders."""
    return f'recipes/seller_{instance.seller.id}/{filename}'


class Recipe(models.Model):
    """
    A recipe created by a Seller.
    Images are compressed asynchronously via Celery after upload.
    """
    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='recipes',
        help_text='The seller who created this recipe.',
    )
    name = models.CharField(max_length=255, help_text='Name of the recipe.')
    description = models.TextField(help_text='Detailed description of the recipe.')
    image = models.ImageField(
        upload_to=recipe_image_upload_path,
        help_text='Recipe image (will be compressed asynchronously).',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Recipe'
        verbose_name_plural = 'Recipes'
        indexes = [
            models.Index(fields=['seller']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f'{self.name} by {self.seller.username}'
