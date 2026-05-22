from rest_framework import viewsets
from .models import Item
from .serializers import ItemSerializer

class ItemViewSet(viewsets.ModelViewSet):
    # API буде віддавати лише активні товари
    queryset = Item.objects.filter(is_active=True).order_by('-created_at')
    serializer_class = ItemSerializer