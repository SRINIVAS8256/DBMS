# """
# Django Admin configuration
# """

# from django.contrib import admin
# from .models import (
#     User, Role, UserRole, Category, Product, Inventory, Cart, Order,
#     OrderItem, Payment, Review, AuditLog
# )


# @admin.register(User)
# class UserAdmin(admin.ModelAdmin):
#     list_display = ['username', 'email', 'first_name', 'last_name', 'is_active', 'created_at']
#     list_filter = ['is_active', 'created_at']
#     search_fields = ['username', 'email', 'first_name', 'last_name']


# @admin.register(Role)
# class RoleAdmin(admin.ModelAdmin):
#     list_display = ['role_name', 'role_description']


# @admin.register(UserRole)
# class UserRoleAdmin(admin.ModelAdmin):
#     list_display = ['user', 'role', 'assigned_at']


# @admin.register(Category)
# class CategoryAdmin(admin.ModelAdmin):
#     list_display = ['category_name', 'parent_category']


# @admin.register(Product)
# class ProductAdmin(admin.ModelAdmin):
#     list_display = ['product_name', 'category', 'seller', 'price', 'is_active']
#     list_filter = ['category', 'is_active', 'seller']
#     search_fields = ['product_name', 'sku']


# @admin.register(Inventory)
# class InventoryAdmin(admin.ModelAdmin):
#     list_display = ['product', 'quantity_in_stock', 'quantity_reserved', 'available_quantity']


# @admin.register(Cart)
# class CartAdmin(admin.ModelAdmin):
#     list_display = ['user', 'product', 'quantity', 'added_at']


# @admin.register(Order)
# class OrderAdmin(admin.ModelAdmin):
#     list_display = ['id', 'user', 'status', 'total_amount', 'order_date']
#     list_filter = ['status', 'order_date']
#     search_fields = ['user__username', 'id']


# @admin.register(OrderItem)
# class OrderItemAdmin(admin.ModelAdmin):
#     list_display = ['order', 'product', 'quantity', 'subtotal']


# @admin.register(Payment)
# class PaymentAdmin(admin.ModelAdmin):
#     list_display = ['id', 'order', 'payment_method', 'payment_amount', 'payment_status']


# @admin.register(Review)
# class ReviewAdmin(admin.ModelAdmin):
#     list_display = ['product', 'user', 'rating', 'is_approved']
#     list_filter = ['rating', 'is_approved']


# @admin.register(AuditLog)
# class AuditLogAdmin(admin.ModelAdmin):
#     list_display = ['action_type', 'table_name', 'user', 'action_timestamp']
#     list_filter = ['action_type', 'table_name', 'action_timestamp']
#     readonly_fields = ['action_timestamp']







"""
Django Admin configuration
"""

from django.contrib import admin
from .models import (
    User, Role, UserRole, Category, Product, Inventory,
    Cart, Order, OrderItem, Payment, Review, AuditLog
)

# =========================
# USER ADMIN
# =========================
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('username', 'email', 'first_name', 'last_name')


# =========================
# ROLE ADMIN
# =========================
@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('role_name', 'created_at')


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'assigned_at')


# =========================
# CATEGORY ADMIN
# =========================
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('category_name', 'parent_category', 'created_at')


# =========================
# PRODUCT ADMIN
# =========================
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('product_name', 'category', 'price', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('product_name', 'sku')


# =========================
# INVENTORY ADMIN
# =========================
@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = (
        'product',
        'quantity_in_stock',
        'quantity_reserved',
        'reorder_level'
    )


# =========================
# CART ADMIN
# =========================
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity', 'added_at')


# =========================
# ORDER ADMIN
# =========================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'total_amount', 'order_date')
    list_filter = ('status',)
    search_fields = ('id', 'user__username')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'unit_price')


# =========================
# PAYMENT ADMIN
# =========================
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'order',
        'payment_method',
        'payment_amount',
        'payment_status',
        'payment_date'
    )
    list_filter = ('payment_status', 'payment_method')


# =========================
# REVIEW ADMIN
# =========================
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating',)


# =========================
# AUDIT LOG ADMIN
# =========================
@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'table_name', 'timestamp')
    list_filter = ('action', 'table_name')
    readonly_fields = ('timestamp',)


