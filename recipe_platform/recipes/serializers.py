from rest_framework import serializers
from .models import Recipe


class RecipeSerializer(serializers.ModelSerializer):
    """
    Serializer for Recipe model.
    Includes computed average_rating (annotated in the view queryset).
    Seller info is read-only and auto-set from request.user.
    """
    seller_username = serializers.ReadOnlyField(source='seller.username')
    average_rating = serializers.FloatField(read_only=True, default=None)

    class Meta:
        model = Recipe
        fields = [
            'id',
            'name',
            'description',
            'image',
            'seller',
            'seller_username',
            'average_rating',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'seller', 'seller_username', 'created_at', 'updated_at']

    def validate_image(self, value):
        """Validate image size (max 10 MB)."""
        max_size_mb = 10
        if value.size > max_size_mb * 1024 * 1024:
            raise serializers.ValidationError(
                f'Image file too large. Max size is {max_size_mb} MB.'
            )
        return value

    def create(self, validated_data):
        """Auto-assign the seller from the request context."""
        validated_data['seller'] = self.context['request'].user
        recipe = super().create(validated_data)

        # Trigger async image compression via Celery
        try:
            from recipes.tasks import compress_recipe_image
            compress_recipe_image.delay(recipe.id)
        except Exception as e:
            # Catch broker connection errors so the API doesn't crash if Redis is down
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to trigger image compression task: {e}")

        return recipe
