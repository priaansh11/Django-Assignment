from rest_framework import serializers
from .models import Rating


class RatingSerializer(serializers.ModelSerializer):
    """
    Serializer for creating and displaying Ratings.
    The customer field is set automatically from request.user.
    """
    customer_username = serializers.ReadOnlyField(source='customer.username')
    recipe_name = serializers.ReadOnlyField(source='recipe.name')

    class Meta:
        model = Rating
        fields = [
            'id',
            'recipe',
            'recipe_name',
            'customer',
            'customer_username',
            'score',
            'review',
            'created_at',
        ]
        read_only_fields = ['id', 'customer', 'customer_username', 'recipe_name', 'created_at']

    def validate(self, data):
        """Ensure a customer cannot rate the same recipe twice."""
        request = self.context.get('request')
        if request and Rating.objects.filter(
            recipe=data['recipe'], customer=request.user
        ).exists():
            raise serializers.ValidationError(
                'You have already rated this recipe.'
            )
        return data

    def create(self, validated_data):
        """Auto-assign the customer from request context."""
        validated_data['customer'] = self.context['request'].user
        return super().create(validated_data)


class RatingListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing ratings on a recipe."""
    customer_username = serializers.ReadOnlyField(source='customer.username')

    class Meta:
        model = Rating
        fields = ['id', 'customer_username', 'score', 'review', 'created_at']
