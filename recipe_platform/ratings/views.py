from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Rating
from .serializers import RatingSerializer, RatingListSerializer
from .permissions import IsCustomerPermission


class RatingCreateView(generics.CreateAPIView):
    """
    POST /api/ratings/
    Create a new rating for a recipe. Customers only.
    A customer cannot rate the same recipe twice (validated in serializer).
    """
    queryset = Rating.objects.select_related('recipe', 'customer').all()
    serializer_class = RatingSerializer
    permission_classes = [IsAuthenticated, IsCustomerPermission]


class RatingListView(generics.ListAPIView):
    """
    GET /api/ratings/?recipe=<id>
    List all ratings for a specific recipe.
    Any authenticated user can view ratings.
    """
    serializer_class = RatingListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Rating.objects.select_related('customer', 'recipe').all()
        recipe_id = self.request.query_params.get('recipe')
        if recipe_id:
            queryset = queryset.filter(recipe_id=recipe_id)
        return queryset
