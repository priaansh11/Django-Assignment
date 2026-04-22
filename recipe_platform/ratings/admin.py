from django.contrib import admin
from .models import Rating


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    """Admin panel configuration for Rating."""
    list_display = ('recipe', 'customer', 'score', 'created_at')
    list_filter = ('score', 'created_at')
    search_fields = ('recipe__name', 'customer__username')
    ordering = ('-created_at',)
    raw_id_fields = ('recipe', 'customer')
