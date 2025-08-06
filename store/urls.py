from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('products/', views.product_list, name='product_list'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    
    # Cart functionality
    path('cart/', views.cart_detail, name='cart'),
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('update-cart-item/', views.update_cart_item, name='update_cart_item'),
    path('remove-from-cart/', views.remove_from_cart, name='remove_from_cart'),
    
    # Checkout and orders
    path('checkout/', views.checkout, name='checkout'),
    path('order-confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('orders/', views.order_history, name='order_history'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    
    # Authentication
    path('register/', views.register, name='register'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # AJAX endpoints
    path('search-products/', views.search_products, name='search_products'),
    path('cart-count/', views.cart_count, name='cart_count'),
    path('test-csrf/', views.test_csrf, name='test_csrf'),
    
    # Promo code endpoints
    path('apply-promo-code/', views.apply_promo_code, name='apply_promo_code'),
    path('collect-promo-code/', views.collect_promo_code, name='collect_promo_code'),
] 