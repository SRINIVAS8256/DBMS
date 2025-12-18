# """
# Django Models for Advanced E-Commerce Management System

# These models map to the database tables defined in the SQL schema.
# Note: Some tables are managed via raw SQL (triggers, stored procedures),
# but we define models here for Django ORM convenience where appropriate.
# """

# from django.db import models
# from django.contrib.auth.models import AbstractUser
# from django.contrib.auth.hashers import make_password, check_password


# class User(AbstractUser):
#     """
#     Extended User model that maps to the users table.
#     Stores authentication information with hashed passwords.
#     """
#     email = models.EmailField(unique=True)
#     phone = models.CharField(max_length=20, blank=True, null=True)
#     address = models.TextField(blank=True, null=True)
#     city = models.CharField(max_length=50, blank=True, null=True)
#     state = models.CharField(max_length=50, blank=True, null=True)
#     zip_code = models.CharField(max_length=10, blank=True, null=True)
#     country = models.CharField(max_length=50, default='USA')
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     # Note: is_active is already in AbstractUser, no need to redefine
    
#     class Meta:
#         db_table = 'users'
#         verbose_name = 'User'
#         verbose_name_plural = 'Users'
    
#     def set_password(self, raw_password):
#         """Override to use our password hashing"""
#         self.password = make_password(raw_password)
    
#     def check_password(self, raw_password):
#         """Check password using Django's password checking"""
#         return check_password(raw_password, self.password)
    
#     def __str__(self):
#         return self.username


# class Role(models.Model):
#     """Role model for RBAC (Role-Based Access Control)"""
#     ADMIN = 'ADMIN'
#     SELLER = 'SELLER'
#     CUSTOMER = 'CUSTOMER'
    
#     ROLE_CHOICES = [
#         (ADMIN, 'Administrator'),
#         (SELLER, 'Seller'),
#         (CUSTOMER, 'Customer'),
#     ]
    
#     role_name = models.CharField(max_length=20, choices=ROLE_CHOICES, unique=True)
#     role_description = models.TextField(blank=True, null=True)
#     permissions = models.JSONField(default=dict, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)
    
#     class Meta:
#         db_table = 'roles'
    
#     def __str__(self):
#         return self.role_name


# class UserRole(models.Model):
#     """Junction table for User-Role many-to-many relationship"""
#     user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
#     role = models.ForeignKey(Role, on_delete=models.CASCADE)
#     assigned_at = models.DateTimeField(auto_now_add=True)
#     assigned_by = models.ForeignKey(
#         User, 
#         on_delete=models.SET_NULL, 
#         null=True, 
#         related_name='role_assignments'
#     )
    
#     class Meta:
#         db_table = 'user_roles'
#         unique_together = ['user', 'role']
    
#     def __str__(self):
#         return f"{self.user.username} - {self.role.role_name}"


# class Category(models.Model):
#     """Product categories"""
#     category_name = models.CharField(max_length=100, unique=True)
#     category_description = models.TextField(blank=True, null=True)
#     parent_category = models.ForeignKey(
#         'self',
#         on_delete=models.SET_NULL,
#         null=True,
#         blank=True,
#         related_name='subcategories'
#     )
#     created_at = models.DateTimeField(auto_now_add=True)
    
#     class Meta:
#         db_table = 'categories'
#         verbose_name_plural = 'Categories'
    
#     def __str__(self):
#         return self.category_name


# class Product(models.Model):
#     """Product information"""
#     product_name = models.CharField(max_length=200)
#     product_description = models.TextField(blank=True, null=True)
#     category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
#     seller = models.ForeignKey(User, on_delete=models.PROTECT, related_name='products')
#     price = models.DecimalField(max_digits=10, decimal_places=2)
#     discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
#     image_url = models.URLField(max_length=500, blank=True, null=True)
#     sku = models.CharField(max_length=50, unique=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#     is_active = models.BooleanField(default=True)
    
#     class Meta:
#         db_table = 'products'
#         indexes = [
#             models.Index(fields=['category', 'is_active']),
#             models.Index(fields=['seller']),
#             models.Index(fields=['sku']),
#         ]
    
#     @property
#     def discounted_price(self):
#         """Calculate discounted price"""
#         if self.discount_percent > 0:
#             return self.price * (1 - self.discount_percent / 100)
#         return self.price
    
#     def __str__(self):
#         return self.product_name


# class Inventory(models.Model):
#     """Inventory tracking"""
#     product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory_item')
#     quantity_in_stock = models.IntegerField(default=0)
#     quantity_reserved = models.IntegerField(default=0)
#     reorder_level = models.IntegerField(default=10)
#     max_stock_level = models.IntegerField(null=True, blank=True)
#     last_restocked_at = models.DateTimeField(null=True, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
    
#     class Meta:
#         db_table = 'inventory'
#         verbose_name_plural = 'Inventories'
    
#     @property
#     def available_quantity(self):
#         """Calculate available quantity (in stock - reserved)"""
#         return self.quantity_in_stock - self.quantity_reserved
    
#     def __str__(self):
#         return f"{self.product.product_name} - Stock: {self.quantity_in_stock}"


# class Cart(models.Model):
#     """Shopping cart items"""
#     user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items')
#     product = models.ForeignKey(Product, on_delete=models.CASCADE)
#     quantity = models.IntegerField()
#     added_at = models.DateTimeField(auto_now_add=True)
    
#     class Meta:
#         db_table = 'cart'
#         unique_together = ['user', 'product']
    
#     def __str__(self):
#         return f"{self.user.username} - {self.product.product_name} x{self.quantity}"


# class Order(models.Model):
#     """Customer orders"""
#     STATUS_CHOICES = [
#         ('PENDING', 'Pending'),
#         ('CONFIRMED', 'Confirmed'),
#         ('PROCESSING', 'Processing'),
#         ('SHIPPED', 'Shipped'),
#         ('DELIVERED', 'Delivered'),
#         ('CANCELLED', 'Cancelled'),
#         ('RETURNED', 'Returned'),
#     ]
    
#     user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='orders')
#     order_date = models.DateTimeField(auto_now_add=True)
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
#     total_amount = models.DecimalField(max_digits=10, decimal_places=2)
#     shipping_address = models.TextField()
#     shipping_city = models.CharField(max_length=50)
#     shipping_state = models.CharField(max_length=50)
#     shipping_zip = models.CharField(max_length=10)
#     shipping_country = models.CharField(max_length=50, default='USA')
#     notes = models.TextField(blank=True, null=True)
    
#     class Meta:
#         db_table = 'orders'
#         indexes = [
#             models.Index(fields=['user', 'order_date']),
#             models.Index(fields=['status']),
#         ]
    
#     def __str__(self):
#         return f"Order #{self.order_id} - {self.user.username}"


# class OrderItem(models.Model):
#     """Items within an order"""
#     order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
#     product = models.ForeignKey(Product, on_delete=models.PROTECT)
#     quantity = models.IntegerField()
#     unit_price = models.DecimalField(max_digits=10, decimal_places=2)
#     discount_applied = models.DecimalField(max_digits=5, decimal_places=2, default=0)
#     subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    
#     class Meta:
#         db_table = 'order_items'
#         unique_together = ['order', 'product']
    
#     def __str__(self):
#         return f"{self.order.order_id} - {self.product.product_name} x{self.quantity}"


# class Payment(models.Model):
#     """Payment transactions"""
#     PAYMENT_METHODS = [
#         ('CREDIT_CARD', 'Credit Card'),
#         ('DEBIT_CARD', 'Debit Card'),
#         ('PAYPAL', 'PayPal'),
#         ('BANK_TRANSFER', 'Bank Transfer'),
#         ('CASH_ON_DELIVERY', 'Cash on Delivery'),
#     ]
    
#     STATUS_CHOICES = [
#         ('PENDING', 'Pending'),
#         ('PROCESSING', 'Processing'),
#         ('COMPLETED', 'Completed'),
#         ('FAILED', 'Failed'),
#         ('REFUNDED', 'Refunded'),
#     ]
    
#     order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='payments')
#     payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
#     payment_amount = models.DecimalField(max_digits=10, decimal_places=2)
#     payment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
#     transaction_id = models.CharField(max_length=100, unique=True, blank=True, null=True)
#     payment_date = models.DateTimeField(auto_now_add=True)
#     processed_at = models.DateTimeField(null=True, blank=True)
    
#     class Meta:
#         db_table = 'payments'
    
#     def __str__(self):
#         return f"Payment #{self.payment_id} - Order #{self.order.order_id}"


# class Review(models.Model):
#     """Product reviews"""
#     product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
#     user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
#     order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True)
#     rating = models.IntegerField()
#     review_text = models.TextField(blank=True, null=True)
#     review_date = models.DateTimeField(auto_now_add=True)
#     is_approved = models.BooleanField(default=False)
    
#     class Meta:
#         db_table = 'reviews'
#         unique_together = ['user', 'product']
    
#     def __str__(self):
#         return f"{self.user.username} - {self.product.product_name} ({self.rating} stars)"


# class AuditLog(models.Model):
#     """Audit logs for security and compliance"""
#     ACTION_TYPES = [
#         ('INSERT', 'Insert'),
#         ('UPDATE', 'Update'),
#         ('DELETE', 'Delete'),
#         ('LOGIN', 'Login'),
#         ('LOGOUT', 'Logout'),
#         ('SELECT', 'Select'),
#     ]
    
#     user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
#     action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
#     table_name = models.CharField(max_length=50)
#     record_id = models.IntegerField(null=True, blank=True)
#     old_values = models.JSONField(null=True, blank=True)
#     new_values = models.JSONField(null=True, blank=True)
#     ip_address = models.GenericIPAddressField(null=True, blank=True)
#     user_agent = models.TextField(blank=True, null=True)
#     action_timestamp = models.DateTimeField(auto_now_add=True)
#     description = models.TextField(blank=True, null=True)
    
#     class Meta:
#         db_table = 'audit_logs'
#         indexes = [
#             models.Index(fields=['user']),
#             models.Index(fields=['table_name', 'action_timestamp']),
#             models.Index(fields=['action_type']),
#         ]
    
#     def __str__(self):
#         return f"{self.action_type} on {self.table_name} by {self.user}"











"""
Django Models for Advanced E-Commerce Management System
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.hashers import make_password, check_password


# ======================================================
# CUSTOM USER MODEL
# ======================================================
class User(AbstractUser):
    """
    Extended User model for authentication and user profile data
    """

    # FIX: Avoid reverse accessor conflicts
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='ecommerce_users',
        blank=True
    )

    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='ecommerce_user_permissions',
        blank=True
    )

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=50, blank=True, null=True)
    state = models.CharField(max_length=50, blank=True, null=True)
    zip_code = models.CharField(max_length=10, blank=True, null=True)
    country = models.CharField(max_length=50, default='USA')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.username


# ======================================================
# ROLE & RBAC MODELS
# ======================================================
class Role(models.Model):
    ADMIN = 'ADMIN'
    SELLER = 'SELLER'
    CUSTOMER = 'CUSTOMER'

    ROLE_CHOICES = [
        (ADMIN, 'Administrator'),
        (SELLER, 'Seller'),
        (CUSTOMER, 'Customer'),
    ]

    role_name = models.CharField(max_length=20, choices=ROLE_CHOICES, unique=True)
    role_description = models.TextField(blank=True, null=True)
    permissions = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'roles'

    def __str__(self):
        return self.role_name


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='assigned_roles'
    )

    class Meta:
        db_table = 'user_roles'
        unique_together = ('user', 'role')

    def __str__(self):
        return f"{self.user.username} - {self.role.role_name}"


# ======================================================
# PRODUCT & CATEGORY
# ======================================================
class Category(models.Model):
    category_name = models.CharField(max_length=100, unique=True)
    category_description = models.TextField(blank=True, null=True)
    parent_category = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subcategories'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.category_name


class Product(models.Model):
    product_name = models.CharField(max_length=200)
    product_description = models.TextField(blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    seller = models.ForeignKey(User, on_delete=models.PROTECT, related_name='products')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    image_url = models.URLField(max_length=500, blank=True, null=True)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    sku = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products'

    @property
    def discounted_price(self):
        """Calculate discounted price"""
        if self.discount_percent and self.discount_percent > 0:
            return float(self.price) * (1 - float(self.discount_percent) / 100)
        return float(self.price)
    
    @property
    def get_image(self):
        """Get product image - either uploaded or URL"""
        if self.image:
            return self.image.url
        elif self.image_url:
            return self.image_url
        return None

    def __str__(self):
        return self.product_name


# ======================================================
# PRODUCT IMAGES (Multiple images per product)
# ======================================================
class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'product_images'

    def __str__(self):
        return f"Image for {self.product.product_name}"


# ======================================================
# INVENTORY
# ======================================================
class Inventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory')
    quantity_in_stock = models.IntegerField(default=0)
    quantity_reserved = models.IntegerField(default=0)
    reorder_level = models.IntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'inventory'

    @property
    def available_quantity(self):
        return self.quantity_in_stock - self.quantity_reserved

    def __str__(self):
        return f"{self.product.product_name} ({self.quantity_in_stock})"


# ======================================================
# CART
# ======================================================
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cart'
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user.username} - {self.product.product_name}"


# ======================================================
# ORDERS
# ======================================================
class Order(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='orders')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_address = models.TextField()
    order_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'orders'

    def __str__(self):
        return f"Order {self.id}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.IntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'order_items'
        unique_together = ('order', 'product')

    @property
    def subtotal(self):
        return float(self.unit_price) * self.quantity

    def __str__(self):
        return f"{self.order.id} - {self.product.product_name}"


# ======================================================
# PAYMENTS
# ======================================================
class Payment(models.Model):
    PAYMENT_METHODS = [
        ('CARD', 'Card'),
        ('UPI', 'UPI'),
        ('COD', 'Cash on Delivery'),
    ]

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]

    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='payments')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    payment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=100, unique=True)
    payment_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payments'

    def __str__(self):
        return f"Payment {self.transaction_id}"


# ======================================================
# REVIEWS
# ======================================================
class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField()
    review_text = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reviews'
        unique_together = ('user', 'product')

    def __str__(self):
        return f"{self.user.username} - {self.product.product_name}"


# ======================================================
# AUDIT LOGS
# ======================================================
class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('INSERT', 'Insert'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    table_name = models.CharField(max_length=50)
    record_id = models.IntegerField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'audit_logs'

    def __str__(self):
        return f"{self.action} - {self.table_name}"
