from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticated
from django.db.models import Avg

from .models import Recipe
from .serializers import RecipeSerializer
from .permissions import IsSellerPermission


class RecipeListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/recipes/        — List all recipes (any authenticated user).
    POST /api/recipes/        — Create a recipe (sellers only).

    Results include average_rating computed via DB annotation.
    Supports search by name and ordering by created_at / average_rating.
    """
    serializer_class = RecipeSerializer
    permission_classes = [IsAuthenticated, IsSellerPermission]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'seller__username']
    ordering_fields = ['created_at', 'average_rating', 'name']
    ordering = ['-created_at']

    def get_queryset(self):
        """
        Optimized queryset:
        - select_related to avoid N+1 on seller lookup
        - annotate with average_rating to compute in a single query
        """
        return (
            Recipe.objects.select_related('seller')
            .annotate(average_rating=Avg('ratings__score'))
            .order_by('-created_at')
        )


class RecipeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/recipes/<pk>/ — Retrieve a recipe (any authenticated user).
    PUT    /api/recipes/<pk>/ — Full update (owning seller only).
    PATCH  /api/recipes/<pk>/ — Partial update (owning seller only).
    DELETE /api/recipes/<pk>/ — Delete (owning seller only).
    """
    serializer_class = RecipeSerializer
    permission_classes = [IsAuthenticated, IsSellerPermission]

    def get_queryset(self):
        return (
            Recipe.objects.select_related('seller')
            .annotate(average_rating=Avg('ratings__score'))
        )
