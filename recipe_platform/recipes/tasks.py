import logging
import os
from celery import shared_task
from django.conf import settings

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def compress_recipe_image(self, recipe_id):
    """
    Asynchronous Celery task to compress a recipe image after upload.

    - Resizes the image to a maximum of 800x800 pixels (preserving aspect ratio).
    - Re-encodes as JPEG with quality=70 to reduce file size.
    - Updates the Recipe model's image field with the new compressed file.

    Args:
        recipe_id (int): Primary key of the Recipe whose image to compress.
    """
    try:
        from PIL import Image
        from recipes.models import Recipe

        recipe = Recipe.objects.get(pk=recipe_id)

        if not recipe.image:
            logger.warning(f'Recipe {recipe_id} has no image to compress.')
            return

        image_path = recipe.image.path

        # Open and compress
        with Image.open(image_path) as img:
            # Convert to RGB (handles PNG with transparency, etc.)
            img = img.convert('RGB')

            # Resize — maintain aspect ratio, max 800x800
            img.thumbnail((800, 800), Image.LANCZOS)

            # Build compressed file path (overwrite with .jpg extension)
            base, _ = os.path.splitext(image_path)
            compressed_path = base + '_compressed.jpg'

            img.save(compressed_path, format='JPEG', quality=70, optimize=True)

        # Update the model's image field to point at the compressed file
        relative_path = os.path.relpath(compressed_path, settings.MEDIA_ROOT)
        # Normalize path separators for storage
        relative_path = relative_path.replace('\\', '/')

        Recipe.objects.filter(pk=recipe_id).update(image=relative_path)

        # Remove the original uncompressed file if it differs
        if os.path.exists(image_path) and image_path != compressed_path:
            os.remove(image_path)

        logger.info(
            f'[compress_recipe_image] Recipe {recipe_id} image compressed → {compressed_path}'
        )

    except Exception as exc:
        logger.error(
            f'[compress_recipe_image] Failed for recipe {recipe_id}: {exc}',
            exc_info=True,
        )
        raise self.retry(exc=exc)
