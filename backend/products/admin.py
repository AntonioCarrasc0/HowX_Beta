from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'type', 'price', 'is_active', 'downloadable', 'requires_shipping', 'created_at')
    list_filter = ('type', 'is_active', 'downloadable', 'requires_shipping')
    search_fields = ('title', 'description')
    filter_horizontal = ('components',)
