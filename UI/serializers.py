from rest_framework import serializers
from .models import Item

class ItemSerializer(serializers.ModelSerializer):
    # Додаємо назву категорії для зручності читання в API
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Item
        fields = [
            'id', 'title', 'category', 'category_name',
            'price', 'image', 'description',
            'characteristics', 'is_active'
        ]