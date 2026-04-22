from django.contrib import admin
from .models import Recipe


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    """Admin panel configuration for Recipe."""
    list_display = ('name', 'seller', 'created_at', 'updated_at')
    list_filter = ('seller', 'created_at')
    search_fields = ('name', 'description', 'seller__username')
    ordering = ('-created_at',)
    raw_id_fields = ('seller',)
