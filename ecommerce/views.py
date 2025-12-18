"""
Views for Advanced E-Commerce Management System

This module contains all view functions for:
- Customer interface (browse, cart, checkout, orders)
- Admin interface (manage everything)
- Seller interface (manage products, view sales)
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import connection
from django.db import models
from django.db.models import Q, Sum, Count, Avg, F
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from datetime import datetime, date
import json

from .models import (
    User, Role, UserRole, Category, Product, Inventory, Cart, Order, 
    OrderItem, Payment, Review, AuditLog
)
from .forms import UserRegistrationForm, ProductForm, ReviewForm
from .decorators import role_required, get_user_roles, has_role
from .db_utils import (
    place_order, process_payment, cancel_order, calculate_order_total,
    check_product_availability, get_daily_sales_report, get_monthly_revenue_per_product,
    log_user_login
)


# ============================================================================
# AUTHENTICATION VIEWS
# ============================================================================

def register_view(request):
    """User registration"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration successful! Please login.')
            # Log registration
            try:
                log_user_login(user.id, request.META.get('REMOTE_ADDR'), 
                             request.META.get('HTTP_USER_AGENT', ''))
            except:
                pass
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'ecommerce/register.html', {'form': form})


def login_view(request):
    """User login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        try:
            user = User.objects.get(username=username)
            if user.check_password(password) and user.is_active:
                login(request, user)
                # Log login to audit_logs
                try:
                    log_user_login(user.id, request.META.get('REMOTE_ADDR'), 
                                 request.META.get('HTTP_USER_AGENT', ''))
                except:
                    pass
                messages.success(request, f'Welcome, {user.username}!')
                
                # Redirect based on role
                roles = get_user_roles(user.id)
                if 'ADMIN' in roles:
                    return redirect('admin_dashboard')
                elif 'SELLER' in roles:
                    return redirect('seller_dashboard')
                else:
                    return redirect('home')
            else:
                messages.error(request, 'Invalid credentials or inactive account.')
        except User.DoesNotExist:
            messages.error(request, 'Invalid credentials.')
    
    return render(request, 'ecommerce/login.html')


def logout_view(request):
    """User logout"""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


# ============================================================================
# CUSTOMER VIEWS
# ============================================================================

def home_view(request):
    """Home page - product listing"""
    products = Product.objects.filter(is_active=True).select_related('category', 'seller')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(product_name__icontains=search_query) |
            Q(product_description__icontains=search_query)
        )
    
    # Category filter
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    categories = Category.objects.all()
    
    context = {
        'products': products[:20],  # Pagination would be better
        'categories': categories,
        'search_query': search_query,
    }
    return render(request, 'ecommerce/home.html', context)


def product_detail_view(request, product_id):
    """Product detail page"""
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    
    # Get inventory status
    try:
        inventory = product.inventory
        available = inventory.quantity_in_stock - inventory.quantity_reserved
    except:
        inventory = None
        available = 0
    
    # Get reviews
    reviews = Review.objects.filter(product=product).select_related('user')[:10]
    
    # Check if user can review (has purchased)
    can_review = False
    if request.user.is_authenticated:
        can_review = OrderItem.objects.filter(
            order__user=request.user,
            product=product,
            order__status__in=['DELIVERED', 'SHIPPED']
        ).exists()
    
    # Handle review submission
    if request.method == 'POST' and request.user.is_authenticated:
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            messages.success(request, 'Review submitted! It will be visible after approval.')
            return redirect('product_detail', product_id=product_id)
    else:
        review_form = ReviewForm()
    
    context = {
        'product': product,
        'inventory': inventory if 'inventory' in locals() else None,
        'available': available,
        'reviews': reviews,
        'review_form': review_form,
        'can_review': can_review,
    }
    return render(request, 'ecommerce/product_detail.html', context)


@login_required
def add_to_cart_view(request, product_id):
    """Add product to cart"""
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=product_id, is_active=True)
        quantity = int(request.POST.get('quantity', 1))
        
        # Check availability
        try:
            inv = product.inventory
            if inv.quantity_in_stock - inv.quantity_reserved < quantity:
                messages.error(request, 'Insufficient inventory!')
                return redirect('product_detail', product_id=product_id)
        except:
            pass  # No inventory record, allow adding to cart
        
        # Add to cart (update if exists, create if not)
        cart_item, created = Cart.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        messages.success(request, f'{product.product_name} added to cart!')
    return redirect('cart')


@login_required
def cart_view(request):
    """View shopping cart"""
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    total = sum(item.product.discounted_price * item.quantity for item in cart_items)
    
    context = {
        'cart_items': cart_items,
        'total': total,
    }
    return render(request, 'ecommerce/cart.html', context)


@login_required
def remove_from_cart_view(request, cart_id):
    """Remove item from cart"""
    cart_item = get_object_or_404(Cart, pk=cart_id, user=request.user)
    cart_item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')


@login_required
def checkout_view(request):
    """Checkout page"""
    cart_items = Cart.objects.filter(user=request.user).select_related('product')
    
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty!')
        return redirect('cart')
    
    total = sum(item.product.discounted_price * item.quantity for item in cart_items)
    
    if request.method == 'POST':
        # Get shipping address from form
        shipping_address = request.POST.get('shipping_address')
        shipping_city = request.POST.get('shipping_city')
        shipping_state = request.POST.get('shipping_state')
        shipping_zip = request.POST.get('shipping_zip')
        
        full_address = f"{shipping_address}, {shipping_city}, {shipping_state} {shipping_zip}"
        
        try:
            from django.db import transaction
            with transaction.atomic():
                # Create order
                order = Order.objects.create(
                    user=request.user,
                    total_amount=total,
                    shipping_address=full_address,
                    status='PENDING'
                )
                
                # Create order items and update inventory
                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        quantity=item.quantity,
                        unit_price=item.product.discounted_price
                    )
                    # Update inventory
                    try:
                        inv = item.product.inventory
                        inv.quantity_reserved += item.quantity
                        inv.save()
                    except:
                        pass
                
                # Clear cart
                cart_items.delete()
            
            messages.success(request, 'Order placed successfully!')
            return redirect('payment', order_id=order.id)
        except Exception as e:
            messages.error(request, f'Error placing order: {str(e)}')
    
    context = {
        'cart_items': cart_items,
        'total': total,
        'user': request.user,
    }
    return render(request, 'ecommerce/checkout.html', context)


@login_required
def payment_view(request, order_id):
    """Process payment"""
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    
    if order.status != 'PENDING':
        messages.error(request, 'Order cannot be paid at this stage.')
        return redirect('order_detail', order_id=order_id)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        try:
            # Call stored procedure to process payment
            process_payment(order.id, float(order.total_amount), payment_method)
            
            # Create payment record
            payment = Payment.objects.create(
                order=order,
                payment_method=payment_method,
                payment_amount=order.total_amount,
                payment_status='COMPLETED',
                transaction_id=f'TXN-{order.id}-{datetime.now().strftime("%Y%m%d%H%M%S")}'
            )
            
            # Update order status
            order.status = 'CONFIRMED'
            order.save()
            
            messages.success(request, 'Payment processed successfully!')
            return redirect('order_detail', order_id=order_id)
        except Exception as e:
            messages.error(request, f'Payment failed: {str(e)}')
    
    context = {
        'order': order,
    }
    return render(request, 'ecommerce/payment.html', context)


@login_required
def order_history_view(request):
    """View order history"""
    orders = Order.objects.filter(user=request.user).order_by('-order_date')
    
    context = {
        'orders': orders,
    }
    return render(request, 'ecommerce/order_history.html', context)


@login_required
def order_detail_view(request, order_id):
    """View order details"""
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    order_items = OrderItem.objects.filter(order=order).select_related('product')
    
    # Check if payment exists
    try:
        payment = Payment.objects.filter(order=order, payment_status='COMPLETED').latest('payment_date')
    except:
        payment = None
    
    context = {
        'order': order,
        'order_items': order_items,
        'payment': payment,
    }
    return render(request, 'ecommerce/order_detail.html', context)


@login_required
def cancel_order_view(request, order_id):
    """Cancel an order"""
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    
    if order.status in ['DELIVERED', 'SHIPPED']:
        messages.error(request, 'Cannot cancel order that has been shipped or delivered.')
        return redirect('order_detail', order_id=order_id)
    
    if request.method == 'POST':
        try:
            cancel_order(order_id)
            order.refresh_from_db()
            messages.success(request, 'Order cancelled successfully!')
        except Exception as e:
            messages.error(request, f'Error cancelling order: {str(e)}')
        return redirect('order_detail', order_id=order_id)
    
    context = {'order': order}
    return render(request, 'ecommerce/cancel_order.html', context)


# ============================================================================
# ADMIN VIEWS
# ============================================================================

@login_required
@role_required('ADMIN')
def admin_dashboard_view(request):
    """Admin dashboard"""
    # Get statistics
    total_users = User.objects.count()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_revenue = Order.objects.filter(status__in=['DELIVERED', 'CONFIRMED', 'SHIPPED']).aggregate(
        Sum('total_amount')
    )['total_amount__sum'] or 0
    
    # Recent orders
    recent_orders = Order.objects.select_related('user').order_by('-order_date')[:10]
    
    # Low stock items using ORM
    low_stock_items = Inventory.objects.filter(
        quantity_in_stock__lte=models.F('reorder_level')
    ).select_related('product')[:10]
    
    context = {
        'total_users': total_users,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'low_stock_items': low_stock_items,
    }
    return render(request, 'ecommerce/admin/dashboard.html', context)


@login_required
@role_required('ADMIN')
def admin_products_view(request):
    """Admin product management"""
    products = Product.objects.select_related('category', 'seller').all()
    
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        action = request.POST.get('action')
        
        if action == 'delete':
            product = get_object_or_404(Product, pk=product_id)
            product.delete()
            messages.success(request, 'Product deleted.')
        elif action == 'toggle_active':
            product = get_object_or_404(Product, pk=product_id)
            product.is_active = not product.is_active
            product.save()
            messages.success(request, 'Product status updated.')
    
    context = {
        'products': products,
    }
    return render(request, 'ecommerce/admin/products.html', context)


@login_required
@role_required('ADMIN')
def admin_orders_view(request):
    """Admin order management"""
    orders = Order.objects.select_related('user').order_by('-order_date')
    
    # Status filter
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('status')
        order = get_object_or_404(Order, pk=order_id)
        order.status = new_status
        order.save()
        messages.success(request, 'Order status updated.')
    
    context = {
        'orders': orders,
        'status_filter': status_filter,
    }
    return render(request, 'ecommerce/admin/orders.html', context)


@login_required
@role_required('ADMIN')
def admin_users_view(request):
    """Admin user management"""
    users = User.objects.all()
    
    context = {
        'users': users,
    }
    return render(request, 'ecommerce/admin/users.html', context)


@login_required
@role_required('ADMIN')
def admin_audit_logs_view(request):
    """View audit logs"""
    logs = AuditLog.objects.select_related('user').order_by('-timestamp')[:100]
    
    # Filter by action type
    action_filter = request.GET.get('action')
    if action_filter:
        logs = logs.filter(action=action_filter)
    
    context = {
        'logs': logs,
        'action_filter': action_filter,
    }
    return render(request, 'ecommerce/admin/audit_logs.html', context)


@login_required
@role_required('ADMIN')
def admin_reports_view(request):
    """Admin reports"""
    today = date.today()
    now = datetime.now()
    
    # Daily sales - orders today
    daily_sales = Order.objects.filter(
        order_date__date=today,
        status__in=['DELIVERED', 'CONFIRMED', 'SHIPPED', 'PENDING']
    ).aggregate(
        total_orders=Count('id'),
        total_revenue=Sum('total_amount')
    )
    
    # Monthly revenue per product
    monthly_revenue = OrderItem.objects.filter(
        order__order_date__year=now.year,
        order__order_date__month=now.month,
        order__status__in=['DELIVERED', 'CONFIRMED', 'SHIPPED']
    ).values('product__product_name').annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum(F('unit_price') * F('quantity'))
    ).order_by('-total_revenue')[:20]
    
    # Product sales summary
    product_sales = OrderItem.objects.values(
        'product__product_name', 'product__category__category_name'
    ).annotate(
        total_orders=Count('order', distinct=True),
        total_quantity=Sum('quantity'),
        total_revenue=Sum(F('unit_price') * F('quantity'))
    ).order_by('-total_revenue')[:20]
    
    context = {
        'daily_sales': daily_sales,
        'monthly_revenue': monthly_revenue,
        'product_sales': product_sales,
    }
    return render(request, 'ecommerce/admin/reports.html', context)


# ============================================================================
# SELLER VIEWS
# ============================================================================

@login_required
@role_required('SELLER')
def seller_dashboard_view(request):
    """Seller dashboard"""
    # Get seller's products
    seller_products = Product.objects.filter(seller=request.user)
    total_products = seller_products.count()
    
    # Get seller's orders
    seller_orders = Order.objects.filter(items__product__seller=request.user).distinct()
    total_orders = seller_orders.count()
    
    # Calculate revenue
    total_revenue = OrderItem.objects.filter(
        product__seller=request.user,
        order__status__in=['DELIVERED', 'CONFIRMED', 'SHIPPED']
    ).aggregate(
        total=Sum(F('unit_price') * F('quantity'))
    )['total'] or 0
    
    # Recent orders for seller's products
    recent_orders = seller_orders.order_by('-order_date')[:10]
    
    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
    }
    return render(request, 'ecommerce/seller/dashboard.html', context)


@login_required
@role_required('SELLER')
def seller_products_view(request):
    """Seller product management"""
    products = Product.objects.filter(seller=request.user).select_related('category')
    categories = Category.objects.all()
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'delete':
            product_id = request.POST.get('product_id')
            product = get_object_or_404(Product, pk=product_id, seller=request.user)
            product.delete()
            messages.success(request, 'Product deleted!')
            return redirect('seller_products')
        
        elif action == 'toggle':
            product_id = request.POST.get('product_id')
            product = get_object_or_404(Product, pk=product_id, seller=request.user)
            product.is_active = not product.is_active
            product.save()
            messages.success(request, 'Product status updated!')
            return redirect('seller_products')
        
        else:
            # Create new product manually
            try:
                product_name = request.POST.get('product_name')
                sku = request.POST.get('sku')
                product_description = request.POST.get('product_description', '')
                category_id = request.POST.get('category')
                price = request.POST.get('price')
                discount_percent = request.POST.get('discount_percent', 0) or 0
                image_url = request.POST.get('image_url', '')
                initial_stock = int(request.POST.get('initial_stock', 10) or 10)
                
                # Validate required fields
                if not all([product_name, sku, category_id, price]):
                    messages.error(request, 'Please fill all required fields!')
                    return redirect('seller_products')
                
                category = get_object_or_404(Category, pk=category_id)
                
                # Create product
                product = Product.objects.create(
                    product_name=product_name,
                    product_description=product_description,
                    category=category,
                    seller=request.user,
                    price=price,
                    discount_percent=discount_percent,
                    image_url=image_url,
                    sku=sku,
                    is_active=True
                )
                
                # Handle image upload
                if 'image' in request.FILES:
                    product.image = request.FILES['image']
                    product.save()
                
                # Create inventory record
                Inventory.objects.create(
                    product=product,
                    quantity_in_stock=initial_stock,
                    quantity_reserved=0,
                    reorder_level=10
                )
                
                messages.success(request, f'Product "{product_name}" created successfully!')
                return redirect('seller_products')
            except Exception as e:
                messages.error(request, f'Error creating product: {str(e)}')
    else:
        form = ProductForm()
    
    context = {
        'products': products,
        'form': form,
        'categories': categories,
    }
    return render(request, 'ecommerce/seller/products.html', context)


@login_required
@role_required('SELLER')
def seller_inventory_view(request):
    """Seller inventory management"""
    products = Product.objects.filter(seller=request.user)
    inventory_items = Inventory.objects.filter(product__in=products).select_related('product')
    
    if request.method == 'POST':
        inventory_id = request.POST.get('inventory_id')
        quantity = int(request.POST.get('quantity', 0))
        inventory = get_object_or_404(Inventory, pk=inventory_id, product__seller=request.user)
        inventory.quantity_in_stock = quantity
        inventory.save()
        messages.success(request, 'Inventory updated!')
    
    context = {
        'inventory_items': inventory_items,
    }
    return render(request, 'ecommerce/seller/inventory.html', context)


@login_required
@role_required('SELLER')
def seller_sales_view(request):
    """Seller sales reports"""
    # Get sales for seller's products using ORM
    from django.db.models import F
    sales_data = OrderItem.objects.filter(
        product__seller=request.user,
        order__status__in=['DELIVERED', 'CONFIRMED', 'SHIPPED']
    ).values('product__id', 'product__product_name').annotate(
        total_orders=Count('order', distinct=True),
        total_quantity_sold=Sum('quantity'),
        total_revenue=Sum(F('unit_price') * F('quantity'))
    ).order_by('-total_revenue')
    
    context = {
        'sales_data': sales_data,
    }
    return render(request, 'ecommerce/seller/sales.html', context)






