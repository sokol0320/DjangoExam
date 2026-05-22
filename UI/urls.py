from django.urls import path, include
from django.contrib.auth import views as auth_views
from rest_framework.routers import DefaultRouter
from . import views, api_views

router = DefaultRouter()
router.register(r'items', api_views.ItemViewSet, basename='item')

urlpatterns = [
    path('', views.index, name='index'),
    path('item/<int:pk>/', views.item_detail, name='item_detail'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='index'), name='logout'),

    # Кошик
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    # НОВИЙ МАРШРУТ: для кнопок + і -
    path('cart/update/<int:pk>/<str:action>/', views.update_cart, name='update_cart'),

    # Замовлення
    path('my-orders/', views.my_orders, name='my_orders'),
    path('dashboard/', views.manager_dashboard, name='manager_dashboard'),
    path('order/new/', views.create_order, name='create_order'),
    path('order/<int:pk>/edit/', views.edit_order, name='edit_order'),

    # ВИПРАВЛЕННЯ ПОМИЛКИ NoReverseMatch:
    path('order/<int:pk>/', views.order_detail, name='order_detail'),

    path('api/', include(router.urls)),
]