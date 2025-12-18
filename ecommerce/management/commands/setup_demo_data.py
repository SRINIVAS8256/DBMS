"""
Management command to setup demo data for presentation
Demonstrates advanced DBMS concepts:
- Stored Procedures, Functions, Triggers
- Views, Indexes
- Transactions, ACID properties
- Role-Based Access Control
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from ecommerce.models import (
    User, Role, UserRole, Category, Product, Inventory, 
    Cart, Order, OrderItem, Payment, Review, AuditLog
)
import random


class Command(BaseCommand):
    help = 'Setup demo data for e-commerce presentation'

    def handle(self, *args, **options):
        self.stdout.write('Setting up demo data...\n')
        
        with transaction.atomic():
            # Create Roles
            self.stdout.write('Creating roles...')
            admin_role, _ = Role.objects.get_or_create(role_name='ADMIN', defaults={'role_description': 'Administrator with full access'})
            seller_role, _ = Role.objects.get_or_create(role_name='SELLER', defaults={'role_description': 'Product seller'})
            customer_role, _ = Role.objects.get_or_create(role_name='CUSTOMER', defaults={'role_description': 'Regular customer'})
            
            # Create Admin User
            self.stdout.write('Creating users...')
            admin_user, created = User.objects.get_or_create(
                username='admin',
                defaults={
                    'email': 'admin@example.com',
                    'first_name': 'Admin',
                    'last_name': 'User',
                    'is_staff': True,
                    'is_superuser': True,
                }
            )
            if created:
                admin_user.set_password('admin123')
                admin_user.save()
                UserRole.objects.get_or_create(user=admin_user, role=admin_role)
            
            # Create Seller Users
            sellers = []
            for i in range(1, 4):
                seller, created = User.objects.get_or_create(
                    username=f'seller{i}',
                    defaults={
                        'email': f'seller{i}@example.com',
                        'first_name': f'Seller',
                        'last_name': f'{i}',
                    }
                )
                if created:
                    seller.set_password('seller123')
                    seller.save()
                    UserRole.objects.get_or_create(user=seller, role=seller_role)
                sellers.append(seller)
            
            # Create Customer Users
            customers = []
            for i in range(1, 6):
                customer, created = User.objects.get_or_create(
                    username=f'customer{i}',
                    defaults={
                        'email': f'customer{i}@example.com',
                        'first_name': f'Customer',
                        'last_name': f'{i}',
                        'address': f'{i}23 Main Street',
                        'city': 'New York',
                        'state': 'NY',
                        'zip_code': '10001',
                    }
                )
                if created:
                    customer.set_password('customer123')
                    customer.save()
                    UserRole.objects.get_or_create(user=customer, role=customer_role)
                customers.append(customer)
            
            # Create Categories
            self.stdout.write('Creating categories...')
            categories_data = [
                ('Electronics', 'Electronic devices and gadgets'),
                ('Clothing', 'Fashion and apparel'),
                ('Books', 'Books and educational materials'),
                ('Home & Kitchen', 'Home appliances and kitchenware'),
                ('Sports', 'Sports equipment and accessories'),
            ]
            categories = []
            for name, desc in categories_data:
                cat, _ = Category.objects.get_or_create(category_name=name, defaults={'category_description': desc})
                categories.append(cat)
            
            # Create Products with real images
            self.stdout.write('Creating products...')
            products_data = [
                ('iPhone 15 Pro', 'Latest Apple smartphone with A17 Pro chip, titanium design, 48MP camera system', 0, 999.99, 5, 'IP15PRO', 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=500'),
                ('Samsung Galaxy S24', 'Flagship Android phone with AI features, 200MP camera', 0, 899.99, 10, 'SGS24', 'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=500'),
                ('MacBook Pro 14"', 'Professional laptop with M3 chip, Liquid Retina XDR display', 0, 1999.99, 0, 'MBP14', 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=500'),
                ('Dell XPS 15', 'Premium Windows laptop with 4K OLED display', 0, 1499.99, 8, 'DXPS15', 'https://images.unsplash.com/photo-1593642632559-0c6d3fc62b89?w=500'),
                ('Sony WH-1000XM5', 'Industry-leading noise cancelling wireless headphones', 0, 349.99, 15, 'SNWH5', 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500'),
                ("Levi's 501 Jeans", 'Original straight leg jeans, classic American style', 1, 79.99, 20, 'LV501', 'https://images.unsplash.com/photo-1542272604-787c3835535d?w=500'),
                ('Nike Air Max 90', 'Iconic running shoes with visible Air cushioning', 1, 149.99, 10, 'NAM90', 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500'),
                ('Adidas Hoodie', 'Comfortable cotton fleece hoodie, streetwear essential', 1, 69.99, 25, 'ADHD', 'https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=500'),
                ('Python Crash Course', 'Best-selling guide to Python programming for beginners', 2, 39.99, 0, 'PCC', 'https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=500'),
                ('Clean Code', 'A handbook of agile software craftsmanship by Robert Martin', 2, 44.99, 5, 'CLNCD', 'https://images.unsplash.com/photo-1532012197267-da84d127e765?w=500'),
                ('The Pragmatic Programmer', 'Your journey to mastery, 20th anniversary edition', 2, 49.99, 10, 'TPP', 'https://images.unsplash.com/photo-1589998059171-988d887df646?w=500'),
                ('Instant Pot Duo', '7-in-1 electric pressure cooker, 6 quart capacity', 3, 89.99, 20, 'INPOT', 'https://images.unsplash.com/photo-1585515320310-259814833e62?w=500'),
                ('KitchenAid Mixer', 'Professional 5-quart stand mixer, 10+ attachments', 3, 349.99, 0, 'KAM', 'https://images.unsplash.com/photo-1594385208974-2e75f8d7bb48?w=500'),
                ('Premium Yoga Mat', 'Non-slip TPE exercise mat, 6mm thick, eco-friendly', 4, 29.99, 0, 'YGMAT', 'https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=500'),
                ('Adjustable Dumbbells', 'Space-saving 5-52.5lb adjustable dumbbell set', 4, 299.99, 15, 'DBSET', 'https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=500'),
            ]
            
            products = []
            for name, desc, cat_idx, price, discount, sku, image_url in products_data:
                seller = random.choice(sellers)
                prod, created = Product.objects.get_or_create(
                    sku=sku,
                    defaults={
                        'product_name': name,
                        'product_description': desc,
                        'category': categories[cat_idx],
                        'seller': seller,
                        'price': price,
                        'discount_percent': discount,
                        'image_url': image_url,
                        'is_active': True,
                    }
                )
                # Update image URL if product exists but has no image
                if not created and not prod.image_url:
                    prod.image_url = image_url
                    prod.save()
                
                products.append(prod)
                
                # Create Inventory
                Inventory.objects.get_or_create(
                    product=prod,
                    defaults={
                        'quantity_in_stock': random.randint(10, 100),
                        'quantity_reserved': 0,
                        'reorder_level': 10,
                    }
                )
            
            # Create some sample orders
            self.stdout.write('Creating sample orders...')
            statuses = ['PENDING', 'CONFIRMED', 'SHIPPED', 'DELIVERED']
            
            for customer in customers[:3]:
                for _ in range(random.randint(1, 3)):
                    order_products = random.sample(products, random.randint(1, 3))
                    total = sum(p.discounted_price for p in order_products)
                    
                    order = Order.objects.create(
                        user=customer,
                        total_amount=total,
                        shipping_address=f'{customer.address}, {customer.city}, {customer.state} {customer.zip_code}',
                        status=random.choice(statuses)
                    )
                    
                    for prod in order_products:
                        OrderItem.objects.create(
                            order=order,
                            product=prod,
                            quantity=random.randint(1, 2),
                            unit_price=prod.discounted_price
                        )
                    
                    # Create payment for confirmed/shipped/delivered orders
                    if order.status != 'PENDING':
                        Payment.objects.create(
                            order=order,
                            payment_method=random.choice(['CARD', 'UPI', 'COD']),
                            payment_amount=total,
                            payment_status='COMPLETED',
                            transaction_id=f'TXN-{order.id}-DEMO'
                        )
            
            # Create sample reviews
            self.stdout.write('Creating sample reviews...')
            for customer in customers[:3]:
                for prod in random.sample(products, 3):
                    Review.objects.get_or_create(
                        user=customer,
                        product=prod,
                        defaults={
                            'rating': random.randint(3, 5),
                            'review_text': f'Great product! Highly recommend the {prod.product_name}.'
                        }
                    )
        
        self.stdout.write(self.style.SUCCESS('\nDemo data setup complete!'))
        self.stdout.write('\nLogin credentials:')
        self.stdout.write('  Admin: admin / admin123')
        self.stdout.write('  Seller: seller1 / seller123')
        self.stdout.write('  Customer: customer1 / customer123')

