"""
URL Configuration for E-commerce App
"""

from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Customer views
    path('', views.home_view, name='home'),
    path('product/<int:product_id>/', views.product_detail_view, name='product_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/remove/<int:cart_id>/', views.remove_from_cart_view, name='remove_from_cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('payment/<int:order_id>/', views.payment_view, name='payment'),
    path('orders/', views.order_history_view, name='order_history'),
    path('order/<int:order_id>/', views.order_detail_view, name='order_detail'),
    path('order/<int:order_id>/cancel/', views.cancel_order_view, name='cancel_order'),
    
    # Admin views
    path('admin/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin/products/', views.admin_products_view, name='admin_products'),
    path('admin/orders/', views.admin_orders_view, name='admin_orders'),
    path('admin/users/', views.admin_users_view, name='admin_users'),
    path('admin/audit-logs/', views.admin_audit_logs_view, name='admin_audit_logs'),
    path('admin/reports/', views.admin_reports_view, name='admin_reports'),
    
    # Seller views
    path('seller/dashboard/', views.seller_dashboard_view, name='seller_dashboard'),
    path('seller/products/', views.seller_products_view, name='seller_products'),
    path('seller/inventory/', views.seller_inventory_view, name='seller_inventory'),
    path('seller/sales/', views.seller_sales_view, name='seller_sales'),
]











