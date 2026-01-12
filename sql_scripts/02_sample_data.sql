/*
================================================================================
SAMPLE DATA INSERTION SCRIPT
================================================================================
This script inserts sample data for testing and demonstration.
Run this after executing 01_schema.sql
================================================================================
*/

-- ============================================================================
-- INSERT ROLES
-- ============================================================================
INSERT INTO roles (role_name, role_description, permissions) VALUES
('ADMIN', 'Administrator with full system access', '{"manage_users": true, "manage_products": true, "manage_orders": true, "view_reports": true, "manage_roles": true}'),
('SELLER', 'Seller who can manage products and view sales reports', '{"manage_products": true, "view_sales": true, "manage_inventory": true}'),
('CUSTOMER', 'Regular customer who can browse and purchase products', '{"browse_products": true, "purchase": true, "write_reviews": true}');

-- ============================================================================
-- INSERT USERS (Passwords are hashed - in production, use Django's password hashing)
-- ============================================================================
-- Note: Passwords shown here are examples. In production, use Django's make_password()
-- Password 'admin123' hashed with bcrypt: $2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5Ly5vZK5j5kGe
-- Password 'seller123' hashed: $2b$12$3mKJ7zXK9fVQxH2yN8P3rO7vR5tW9xC1yD4eF6gH8iJ0kL2mN4pQ6
-- Password 'customer123' hashed: $2b$12$5nLK8zYL0gWQyH3zO9Q4sP8wS6uX0yD5eG7hI9jK1lL3nO5qR7sT8

INSERT INTO users (username, email, password_hash, first_name, last_name, phone, address, city, state, zip_code, country, is_active) VALUES
('admin', 'admin@ecommerce.com', 'pbkdf2_sha256$600000$dummydummy123456789$abcdefghijklmnopqrstuvwxyz1234567890abcdefghijkl=', 'Admin', 'User', '555-0001', '123 Admin St', 'New York', 'NY', '10001', 'USA', TRUE),
('john_doe', 'john.doe@email.com', 'pbkdf2_sha256$600000$dummydummy123456789$abcdefghijklmnopqrstuvwxyz1234567890abcdefghijkl=', 'John', 'Doe', '555-0002', '456 Customer Ave', 'Los Angeles', 'CA', '90001', 'USA', TRUE),
('jane_smith', 'jane.smith@email.com', 'pbkdf2_sha256$600000$dummydummy123456789$abcdefghijklmnopqrstuvwxyz1234567890abcdefghijkl=', 'Jane', 'Smith', '555-0003', '789 Seller Blvd', 'Chicago', 'IL', '60601', 'USA', TRUE),
('bob_wilson', 'bob.wilson@email.com', 'pbkdf2_sha256$600000$dummydummy123456789$abcdefghijklmnopqrstuvwxyz1234567890abcdefghijkl=', 'Bob', 'Wilson', '555-0004', '321 Buyer Lane', 'Houston', 'TX', '77001', 'USA', TRUE),
('alice_johnson', 'alice.johnson@email.com', 'pbkdf2_sha256$600000$dummydummy123456789$abcdefghijklmnopqrstuvwxyz1234567890abcdefghijkl=', 'Alice', 'Johnson', '555-0005', '654 Shopper Rd', 'Phoenix', 'AZ', '85001', 'USA', TRUE);

-- ============================================================================
-- ASSIGN ROLES TO USERS
-- ============================================================================
INSERT INTO user_roles (user_id, role_id, assigned_by) VALUES
(1, 1, 1),  -- admin is ADMIN
(2, 3, 1),  -- john_doe is CUSTOMER
(3, 2, 1),  -- jane_smith is SELLER
(4, 3, 1),  -- bob_wilson is CUSTOMER
(5, 3, 1);  -- alice_johnson is CUSTOMER

-- ============================================================================
-- INSERT CATEGORIES
-- ============================================================================
INSERT INTO categories (category_name, category_description) VALUES
('Electronics', 'Electronic devices and gadgets'),
('Clothing', 'Apparel and fashion items'),
('Books', 'Books and reading materials'),
('Home & Kitchen', 'Home appliances and kitchen items'),
('Sports & Outdoors', 'Sports equipment and outdoor gear'),
('Toys & Games', 'Toys and games for all ages');

-- ============================================================================
-- INSERT PRODUCTS
-- ============================================================================
INSERT INTO products (product_name, product_description, category_id, seller_id, price, discount_percent, sku, is_active) VALUES
('Laptop Computer', 'High-performance laptop with 16GB RAM and 512GB SSD', 1, 3, 1299.99, 10.00, 'ELEC-LAP-001', TRUE),
('Smartphone', 'Latest smartphone with 128GB storage and dual camera', 1, 3, 699.99, 5.00, 'ELEC-PHO-001', TRUE),
('Wireless Headphones', 'Noise-cancelling wireless headphones with 30-hour battery', 1, 3, 199.99, 0.00, 'ELEC-HEA-001', TRUE),
('T-Shirt', '100% Cotton comfortable t-shirt', 2, 3, 19.99, 0.00, 'CLOT-TSH-001', TRUE),
('Jeans', 'Classic blue denim jeans', 2, 3, 49.99, 15.00, 'CLOT-JEA-001', TRUE),
('Python Programming Book', 'Comprehensive guide to Python programming', 3, 3, 39.99, 0.00, 'BOOK-PYT-001', TRUE),
('Database Design Book', 'Complete guide to database design and implementation', 3, 3, 44.99, 10.00, 'BOOK-DB-001', TRUE),
('Coffee Maker', 'Programmable coffee maker with thermal carafe', 4, 3, 89.99, 0.00, 'HOME-CFM-001', TRUE),
('Kitchen Blender', 'High-speed blender with multiple settings', 4, 3, 79.99, 5.00, 'HOME-BLE-001', TRUE),
('Basketball', 'Official size basketball for outdoor/indoor use', 5, 3, 24.99, 0.00, 'SPOR-BAS-001', TRUE),
('Tennis Racket', 'Professional tennis racket with case', 5, 3, 129.99, 20.00, 'SPOR-TEN-001', TRUE),
('Board Game', 'Classic strategy board game for 2-4 players', 6, 3, 29.99, 0.00, 'TOYS-BGA-001', TRUE);

-- ============================================================================
-- INSERT INVENTORY
-- ============================================================================
INSERT INTO inventory (product_id, quantity_in_stock, quantity_reserved, reorder_level, max_stock_level, last_restocked_at) VALUES
(1, 50, 0, 10, 100, CURRENT_TIMESTAMP),
(2, 100, 0, 20, 200, CURRENT_TIMESTAMP),
(3, 75, 0, 15, 150, CURRENT_TIMESTAMP),
(4, 200, 0, 50, 500, CURRENT_TIMESTAMP),
(5, 150, 0, 30, 300, CURRENT_TIMESTAMP),
(6, 80, 0, 20, 200, CURRENT_TIMESTAMP),
(7, 60, 0, 15, 150, CURRENT_TIMESTAMP),
(8, 40, 0, 10, 100, CURRENT_TIMESTAMP),
(9, 55, 0, 15, 150, CURRENT_TIMESTAMP),
(10, 120, 0, 30, 300, CURRENT_TIMESTAMP),
(11, 45, 0, 10, 100, CURRENT_TIMESTAMP),
(12, 90, 0, 20, 200, CURRENT_TIMESTAMP);

-- ============================================================================
-- INSERT SAMPLE ORDERS (to demonstrate views and reports)
-- ============================================================================
INSERT INTO orders (user_id, order_date, status, total_amount, shipping_address, shipping_city, shipping_state, shipping_zip, shipping_country) VALUES
(2, CURRENT_TIMESTAMP - INTERVAL '10 days', 'DELIVERED', 179.98, '456 Customer Ave', 'Los Angeles', 'CA', '90001', 'USA'),
(4, CURRENT_TIMESTAMP - INTERVAL '8 days', 'DELIVERED', 84.98, '321 Buyer Lane', 'Houston', 'TX', '77001', 'USA'),
(5, CURRENT_TIMESTAMP - INTERVAL '5 days', 'SHIPPED', 699.99, '654 Shopper Rd', 'Phoenix', 'AZ', '85001', 'USA'),
(2, CURRENT_TIMESTAMP - INTERVAL '3 days', 'PROCESSING', 199.99, '456 Customer Ave', 'Los Angeles', 'CA', '90001', 'USA'),
(4, CURRENT_TIMESTAMP - INTERVAL '1 day', 'CONFIRMED', 149.97, '321 Buyer Lane', 'Houston', 'TX', '77001', 'USA');

-- ============================================================================
-- INSERT ORDER ITEMS
-- ============================================================================
INSERT INTO order_items (order_id, product_id, quantity, unit_price, discount_applied, subtotal) VALUES
(1, 4, 2, 19.99, 0.00, 39.98),
(1, 5, 2, 49.99, 15.00, 84.98),
(1, 10, 1, 24.99, 0.00, 24.99),
(1, 12, 1, 29.99, 0.00, 29.99),
(2, 6, 1, 39.99, 0.00, 39.99),
(2, 7, 1, 44.99, 10.00, 40.49),
(3, 2, 1, 699.99, 5.00, 664.99),
(4, 3, 1, 199.99, 0.00, 199.99),
(5, 1, 1, 1299.99, 10.00, 1169.99),
(5, 3, 1, 199.99, 0.00, 199.99);

-- Update order totals to match order_items
UPDATE orders SET total_amount = (
    SELECT SUM(subtotal) FROM order_items WHERE order_id = orders.order_id
);

-- ============================================================================
-- INSERT PAYMENTS
-- ============================================================================
INSERT INTO payments (order_id, payment_method, payment_amount, payment_status, transaction_id, payment_date, processed_at) VALUES
(1, 'CREDIT_CARD', 179.98, 'COMPLETED', 'TXN-001-001', CURRENT_TIMESTAMP - INTERVAL '10 days', CURRENT_TIMESTAMP - INTERVAL '10 days'),
(2, 'DEBIT_CARD', 84.98, 'COMPLETED', 'TXN-002-001', CURRENT_TIMESTAMP - INTERVAL '8 days', CURRENT_TIMESTAMP - INTERVAL '8 days'),
(3, 'PAYPAL', 699.99, 'COMPLETED', 'TXN-003-001', CURRENT_TIMESTAMP - INTERVAL '5 days', CURRENT_TIMESTAMP - INTERVAL '5 days'),
(4, 'CREDIT_CARD', 199.99, 'COMPLETED', 'TXN-004-001', CURRENT_TIMESTAMP - INTERVAL '3 days', CURRENT_TIMESTAMP - INTERVAL '3 days'),
(5, 'CREDIT_CARD', 149.97, 'COMPLETED', 'TXN-005-001', CURRENT_TIMESTAMP - INTERVAL '1 day', CURRENT_TIMESTAMP - INTERVAL '1 day');

-- ============================================================================
-- INSERT REVIEWS
-- ============================================================================
INSERT INTO reviews (product_id, user_id, order_id, rating, review_text, is_approved) VALUES
(4, 2, 1, 5, 'Great quality t-shirt! Very comfortable.', TRUE),
(5, 2, 1, 4, 'Nice jeans, good fit. Would buy again.', TRUE),
(6, 4, 2, 5, 'Excellent book for learning Python. Highly recommend!', TRUE),
(2, 5, 3, 5, 'Amazing smartphone with great features!', TRUE),
(3, 2, 4, 5, 'Best headphones I have ever used. Excellent noise cancellation.', TRUE);

-- ============================================================================
-- SAMPLE DATA INSERTION COMPLETE
-- ============================================================================











