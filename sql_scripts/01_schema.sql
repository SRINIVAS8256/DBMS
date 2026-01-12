/*
================================================================================
ADVANCED E-COMMERCE MANAGEMENT SYSTEM - DATABASE SCHEMA
================================================================================
Database: ecommerce_dbms
Normalization Level: BCNF (Boyce-Codd Normal Form)

This script creates all tables, constraints, indexes, views, triggers,
stored procedures, functions, and cursors for the e-commerce system.

Author: Database Architect
Date: 2024
================================================================================
*/

-- ============================================================================
-- STEP 1: DROP EXISTING OBJECTS (FOR CLEAN INSTALLATION)
-- ============================================================================

-- Drop views first (depend on tables)
DROP VIEW IF EXISTS customer_order_history CASCADE;
DROP VIEW IF EXISTS product_sales_summary CASCADE;
DROP VIEW IF EXISTS financial_revenue_view CASCADE;
DROP VIEW IF EXISTS inventory_status_view CASCADE;

-- Drop triggers
DROP TRIGGER IF EXISTS trg_validate_payment_amount ON payments;
DROP TRIGGER IF EXISTS trg_check_inventory_before_insert ON order_items;
DROP TRIGGER IF EXISTS trg_update_inventory_after_order ON order_items;
DROP TRIGGER IF EXISTS trg_audit_log_insert ON orders;
DROP TRIGGER IF EXISTS trg_audit_order_status_update ON orders;
DROP TRIGGER IF EXISTS trg_prevent_delete_completed_orders ON orders;
DROP TRIGGER IF EXISTS trg_audit_user_login ON users;

-- Drop functions
DROP FUNCTION IF EXISTS calculate_order_total(INTEGER);
DROP FUNCTION IF EXISTS apply_discount_and_tax(INTEGER, NUMERIC, NUMERIC);
DROP FUNCTION IF EXISTS check_product_availability(INTEGER, INTEGER);
DROP FUNCTION IF EXISTS determine_customer_loyalty_level(INTEGER);

-- Drop stored procedures
DROP PROCEDURE IF EXISTS place_order(INTEGER, JSON, NUMERIC);
DROP PROCEDURE IF EXISTS process_payment(INTEGER, NUMERIC, VARCHAR);
DROP PROCEDURE IF EXISTS cancel_order(INTEGER);
DROP PROCEDURE IF EXISTS restock_inventory(INTEGER);

-- Drop tables (in reverse dependency order)
DROP TABLE IF EXISTS audit_logs CASCADE;
DROP TABLE IF EXISTS reviews CASCADE;
DROP TABLE IF EXISTS payments CASCADE;
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS cart CASCADE;
DROP TABLE IF EXISTS inventory CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS user_roles CASCADE;
DROP TABLE IF EXISTS roles CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ============================================================================
-- STEP 2: CREATE TABLES (BCNF NORMALIZED)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Table: users
-- Purpose: Store user authentication information
-- BCNF: Yes (all attributes functionally depend on primary key user_id)
-- ----------------------------------------------------------------------------
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,  -- Auto-incrementing primary key
    username VARCHAR(50) UNIQUE NOT NULL,  -- Unique username constraint
    email VARCHAR(100) UNIQUE NOT NULL,  -- Unique email constraint
    password_hash VARCHAR(255) NOT NULL,  -- Hashed password (never store plain text)
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    address TEXT,
    city VARCHAR(50),
    state VARCHAR(50),
    zip_code VARCHAR(10),
    country VARCHAR(50) DEFAULT 'USA',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    
    -- CHECK constraint for email format
    CONSTRAINT chk_email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    
    -- CHECK constraint for phone format (optional, but if provided must be valid)
    CONSTRAINT chk_phone_format CHECK (phone IS NULL OR phone ~ '^[0-9+\-() ]+$')
);

-- Create index on email for fast login lookups
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_active ON users(is_active);

-- ----------------------------------------------------------------------------
-- Table: roles
-- Purpose: Define user roles for RBAC (Role-Based Access Control)
-- BCNF: Yes
-- ----------------------------------------------------------------------------
CREATE TABLE roles (
    role_id SERIAL PRIMARY KEY,
    role_name VARCHAR(20) UNIQUE NOT NULL,  -- ADMIN, SELLER, CUSTOMER
    role_description TEXT,
    permissions JSONB,  -- JSON object storing permission details
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- CHECK constraint to ensure valid role names
    CONSTRAINT chk_role_name CHECK (role_name IN ('ADMIN', 'SELLER', 'CUSTOMER'))
);

-- Create index on role_name for fast role lookups
CREATE INDEX idx_roles_name ON roles(role_name);

-- ----------------------------------------------------------------------------
-- Table: user_roles
-- Purpose: Many-to-many relationship between users and roles (RBAC junction table)
-- BCNF: Yes (composite primary key)
-- ----------------------------------------------------------------------------
CREATE TABLE user_roles (
    user_id INTEGER NOT NULL,
    role_id INTEGER NOT NULL,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    assigned_by INTEGER,  -- User who assigned this role
    
    PRIMARY KEY (user_id, role_id),
    
    -- FOREIGN KEY constraints with CASCADE rules
    CONSTRAINT fk_user_roles_user FOREIGN KEY (user_id) 
        REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_user_roles_role FOREIGN KEY (role_id) 
        REFERENCES roles(role_id) ON DELETE CASCADE,
    CONSTRAINT fk_user_roles_assigned_by FOREIGN KEY (assigned_by) 
        REFERENCES users(user_id) ON DELETE SET NULL
);

-- Create indexes for fast lookups
CREATE INDEX idx_user_roles_user ON user_roles(user_id);
CREATE INDEX idx_user_roles_role ON user_roles(role_id);

-- ----------------------------------------------------------------------------
-- Table: categories
-- Purpose: Product categories for organization
-- BCNF: Yes
-- ----------------------------------------------------------------------------
CREATE TABLE categories (
    category_id SERIAL PRIMARY KEY,
    category_name VARCHAR(100) UNIQUE NOT NULL,
    category_description TEXT,
    parent_category_id INTEGER,  -- For hierarchical categories (self-referential)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- FOREIGN KEY for parent category (self-referential)
    CONSTRAINT fk_categories_parent FOREIGN KEY (parent_category_id) 
        REFERENCES categories(category_id) ON DELETE SET NULL
);

-- Create index on category_name for fast searches
CREATE INDEX idx_categories_name ON categories(category_name);
CREATE INDEX idx_categories_parent ON categories(parent_category_id);

-- ----------------------------------------------------------------------------
-- Table: products
-- Purpose: Product information
-- BCNF: Yes
-- ----------------------------------------------------------------------------
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    product_description TEXT,
    category_id INTEGER NOT NULL,
    seller_id INTEGER NOT NULL,  -- User who is the seller
    price NUMERIC(10, 2) NOT NULL,  -- Price with 2 decimal places
    discount_percent NUMERIC(5, 2) DEFAULT 0,  -- Discount percentage (0-100)
    image_url VARCHAR(500),
    sku VARCHAR(50) UNIQUE,  -- Stock Keeping Unit (unique identifier)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    
    -- FOREIGN KEY constraints
    CONSTRAINT fk_products_category FOREIGN KEY (category_id) 
        REFERENCES categories(category_id) ON DELETE RESTRICT,
    CONSTRAINT fk_products_seller FOREIGN KEY (seller_id) 
        REFERENCES users(user_id) ON DELETE RESTRICT,
    
    -- CHECK constraints for data integrity
    CONSTRAINT chk_product_price CHECK (price > 0),
    CONSTRAINT chk_discount_percent CHECK (discount_percent >= 0 AND discount_percent <= 100)
);

-- Create indexes for fast product searches
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_seller ON products(seller_id);
CREATE INDEX idx_products_name ON products(product_name);
CREATE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_products_active ON products(is_active);
-- Composite index for common queries (category + active status)
CREATE INDEX idx_products_category_active ON products(category_id, is_active);

-- ----------------------------------------------------------------------------
-- Table: inventory
-- Purpose: Track product inventory levels
-- BCNF: Yes
-- ----------------------------------------------------------------------------
CREATE TABLE inventory (
    inventory_id SERIAL PRIMARY KEY,
    product_id INTEGER UNIQUE NOT NULL,  -- One-to-one with products
    quantity_in_stock INTEGER NOT NULL DEFAULT 0,
    quantity_reserved INTEGER NOT NULL DEFAULT 0,  -- Reserved for pending orders
    reorder_level INTEGER NOT NULL DEFAULT 10,  -- Alert when stock falls below this
    max_stock_level INTEGER,
    last_restocked_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- FOREIGN KEY constraint
    CONSTRAINT fk_inventory_product FOREIGN KEY (product_id) 
        REFERENCES products(product_id) ON DELETE CASCADE,
    
    -- CHECK constraints
    CONSTRAINT chk_quantity_in_stock CHECK (quantity_in_stock >= 0),
    CONSTRAINT chk_quantity_reserved CHECK (quantity_reserved >= 0),
    CONSTRAINT chk_reorder_level CHECK (reorder_level >= 0),
    CONSTRAINT chk_available_quantity CHECK (quantity_in_stock >= quantity_reserved)
);

-- Create index on product_id (already unique, but index helps joins)
CREATE INDEX idx_inventory_product ON inventory(product_id);
CREATE INDEX idx_inventory_stock_level ON inventory(quantity_in_stock);

-- ----------------------------------------------------------------------------
-- Table: cart
-- Purpose: Shopping cart for customers (temporary storage before checkout)
-- BCNF: Yes
-- ----------------------------------------------------------------------------
CREATE TABLE cart (
    cart_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- FOREIGN KEY constraints
    CONSTRAINT fk_cart_user FOREIGN KEY (user_id) 
        REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_cart_product FOREIGN KEY (product_id) 
        REFERENCES products(product_id) ON DELETE CASCADE,
    
    -- CHECK constraint
    CONSTRAINT chk_cart_quantity CHECK (quantity > 0),
    
    -- UNIQUE constraint: one cart entry per user-product combination
    CONSTRAINT uk_cart_user_product UNIQUE (user_id, product_id)
);

-- Create indexes for cart operations
CREATE INDEX idx_cart_user ON cart(user_id);
CREATE INDEX idx_cart_product ON cart(product_id);

-- ----------------------------------------------------------------------------
-- Table: orders
-- Purpose: Customer orders
-- BCNF: Yes
-- ----------------------------------------------------------------------------
CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,  -- Customer who placed the order
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    total_amount NUMERIC(10, 2) NOT NULL,
    shipping_address TEXT NOT NULL,
    shipping_city VARCHAR(50) NOT NULL,
    shipping_state VARCHAR(50) NOT NULL,
    shipping_zip VARCHAR(10) NOT NULL,
    shipping_country VARCHAR(50) DEFAULT 'USA',
    notes TEXT,
    
    -- FOREIGN KEY constraint
    CONSTRAINT fk_orders_user FOREIGN KEY (user_id) 
        REFERENCES users(user_id) ON DELETE RESTRICT,
    
    -- CHECK constraint for order status
    CONSTRAINT chk_order_status CHECK (status IN ('PENDING', 'CONFIRMED', 'PROCESSING', 
                                                   'SHIPPED', 'DELIVERED', 'CANCELLED', 'RETURNED')),
    
    -- CHECK constraint for total amount
    CONSTRAINT chk_order_total CHECK (total_amount > 0)
);

-- Create indexes for order queries
CREATE INDEX idx_orders_user ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_date ON orders(order_date);
-- Composite index for common queries
CREATE INDEX idx_orders_user_date ON orders(user_id, order_date);

-- ----------------------------------------------------------------------------
-- Table: order_items
-- Purpose: Individual items within an order (many-to-many between orders and products)
-- BCNF: Yes (composite primary key)
-- ----------------------------------------------------------------------------
CREATE TABLE order_items (
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(10, 2) NOT NULL,  -- Price at time of order (snapshot)
    discount_applied NUMERIC(5, 2) DEFAULT 0,
    subtotal NUMERIC(10, 2) NOT NULL,  -- quantity * unit_price * (1 - discount_applied/100)
    
    PRIMARY KEY (order_id, product_id),
    
    -- FOREIGN KEY constraints
    CONSTRAINT fk_order_items_order FOREIGN KEY (order_id) 
        REFERENCES orders(order_id) ON DELETE CASCADE,
    CONSTRAINT fk_order_items_product FOREIGN KEY (product_id) 
        REFERENCES products(product_id) ON DELETE RESTRICT,
    
    -- CHECK constraints
    CONSTRAINT chk_order_item_quantity CHECK (quantity > 0),
    CONSTRAINT chk_order_item_price CHECK (unit_price > 0),
    CONSTRAINT chk_order_item_subtotal CHECK (subtotal > 0)
);

-- Create indexes (composite primary key already indexed, but add individual indexes)
CREATE INDEX idx_order_items_product ON order_items(product_id);
-- Composite index for reporting queries
CREATE INDEX idx_order_items_order_product ON order_items(order_id, product_id);

-- ----------------------------------------------------------------------------
-- Table: payments
-- Purpose: Payment transactions
-- BCNF: Yes
-- ----------------------------------------------------------------------------
CREATE TABLE payments (
    payment_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL,
    payment_method VARCHAR(20) NOT NULL,  -- CREDIT_CARD, DEBIT_CARD, PAYPAL, etc.
    payment_amount NUMERIC(10, 2) NOT NULL,
    payment_status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    transaction_id VARCHAR(100) UNIQUE,  -- External payment gateway transaction ID
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP,
    
    -- FOREIGN KEY constraint
    CONSTRAINT fk_payments_order FOREIGN KEY (order_id) 
        REFERENCES orders(order_id) ON DELETE RESTRICT,
    
    -- CHECK constraints
    CONSTRAINT chk_payment_method CHECK (payment_method IN ('CREDIT_CARD', 'DEBIT_CARD', 
                                                             'PAYPAL', 'BANK_TRANSFER', 'CASH_ON_DELIVERY')),
    CONSTRAINT chk_payment_status CHECK (payment_status IN ('PENDING', 'PROCESSING', 
                                                             'COMPLETED', 'FAILED', 'REFUNDED')),
    CONSTRAINT chk_payment_amount CHECK (payment_amount > 0)
);

-- Create indexes for payment queries
CREATE INDEX idx_payments_order ON payments(order_id);
CREATE INDEX idx_payments_status ON payments(payment_status);
CREATE INDEX idx_payments_transaction ON payments(transaction_id);

-- ----------------------------------------------------------------------------
-- Table: reviews
-- Purpose: Product reviews and ratings by customers
-- BCNF: Yes
-- ----------------------------------------------------------------------------
CREATE TABLE reviews (
    review_id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    order_id INTEGER,  -- Link to order (can be NULL for reviews without purchase)
    rating INTEGER NOT NULL,  -- 1 to 5 stars
    review_text TEXT,
    review_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_approved BOOLEAN DEFAULT FALSE,  -- Admin approval for reviews
    
    -- FOREIGN KEY constraints
    CONSTRAINT fk_reviews_product FOREIGN KEY (product_id) 
        REFERENCES products(product_id) ON DELETE CASCADE,
    CONSTRAINT fk_reviews_user FOREIGN KEY (user_id) 
        REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_reviews_order FOREIGN KEY (order_id) 
        REFERENCES orders(order_id) ON DELETE SET NULL,
    
    -- CHECK constraint for rating
    CONSTRAINT chk_review_rating CHECK (rating >= 1 AND rating <= 5),
    
    -- UNIQUE constraint: one review per user per product
    CONSTRAINT uk_reviews_user_product UNIQUE (user_id, product_id)
);

-- Create indexes for review queries
CREATE INDEX idx_reviews_product ON reviews(product_id);
CREATE INDEX idx_reviews_user ON reviews(user_id);
CREATE INDEX idx_reviews_approved ON reviews(is_approved);

-- ----------------------------------------------------------------------------
-- Table: audit_logs
-- Purpose: Audit trail for security and compliance (track all sensitive operations)
-- BCNF: Yes
-- ----------------------------------------------------------------------------
CREATE TABLE audit_logs (
    audit_id SERIAL PRIMARY KEY,
    user_id INTEGER,  -- NULL if system action
    action_type VARCHAR(20) NOT NULL,  -- INSERT, UPDATE, DELETE, LOGIN, LOGOUT
    table_name VARCHAR(50) NOT NULL,
    record_id INTEGER,  -- ID of affected record
    old_values JSONB,  -- Previous values (for UPDATE/DELETE)
    new_values JSONB,  -- New values (for INSERT/UPDATE)
    ip_address INET,
    user_agent TEXT,
    action_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT,
    
    -- FOREIGN KEY constraint (can be NULL for system actions)
    CONSTRAINT fk_audit_logs_user FOREIGN KEY (user_id) 
        REFERENCES users(user_id) ON DELETE SET NULL,
    
    -- CHECK constraint for action type
    CONSTRAINT chk_audit_action_type CHECK (action_type IN ('INSERT', 'UPDATE', 'DELETE', 
                                                             'LOGIN', 'LOGOUT', 'SELECT'))
);

-- Create indexes for audit log queries
CREATE INDEX idx_audit_logs_user ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_table ON audit_logs(table_name);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(action_timestamp);
CREATE INDEX idx_audit_logs_action ON audit_logs(action_type);
-- Composite index for common audit queries
CREATE INDEX idx_audit_logs_table_timestamp ON audit_logs(table_name, action_timestamp);

-- ============================================================================
-- STEP 3: CREATE FUNCTIONS
-- ============================================================================

/*
Function: calculate_order_total
Purpose: Calculate total amount for an order including discounts
Input: order_id (INTEGER)
Returns: NUMERIC (total amount)
*/
CREATE OR REPLACE FUNCTION calculate_order_total(p_order_id INTEGER)
RETURNS NUMERIC AS $$
DECLARE
    v_total NUMERIC(10, 2) := 0;
    v_item_subtotal NUMERIC(10, 2);
BEGIN
    -- Sum all order items subtotals
    SELECT COALESCE(SUM(subtotal), 0)
    INTO v_total
    FROM order_items
    WHERE order_id = p_order_id;
    
    RETURN v_total;
END;
$$ LANGUAGE plpgsql;

/*
Function: apply_discount_and_tax
Purpose: Apply discount percentage and tax rate to calculate final amount
Input: base_amount (NUMERIC), discount_percent (NUMERIC), tax_rate (NUMERIC)
Returns: NUMERIC (final amount after discount and tax)
*/
CREATE OR REPLACE FUNCTION apply_discount_and_tax(
    base_amount NUMERIC,
    discount_percent NUMERIC,
    tax_rate NUMERIC
)
RETURNS NUMERIC AS $$
DECLARE
    v_discounted_amount NUMERIC;
    v_final_amount NUMERIC;
BEGIN
    -- Apply discount
    v_discounted_amount := base_amount * (1 - discount_percent / 100);
    
    -- Apply tax
    v_final_amount := v_discounted_amount * (1 + tax_rate / 100);
    
    RETURN ROUND(v_final_amount, 2);
END;
$$ LANGUAGE plpgsql;

/*
Function: check_product_availability
Purpose: Check if a product has sufficient stock
Input: p_product_id (INTEGER), p_quantity (INTEGER)
Returns: BOOLEAN (TRUE if available, FALSE otherwise)
*/
CREATE OR REPLACE FUNCTION check_product_availability(
    p_product_id INTEGER,
    p_quantity INTEGER
)
RETURNS BOOLEAN AS $$
DECLARE
    v_available_quantity INTEGER;
BEGIN
    -- Get available quantity (in stock - reserved)
    SELECT (quantity_in_stock - quantity_reserved)
    INTO v_available_quantity
    FROM inventory
    WHERE product_id = p_product_id;
    
    -- Return TRUE if available quantity is sufficient
    RETURN COALESCE(v_available_quantity, 0) >= p_quantity;
END;
$$ LANGUAGE plpgsql;

/*
Function: determine_customer_loyalty_level
Purpose: Determine customer loyalty level based on total orders
Input: p_user_id (INTEGER)
Returns: VARCHAR (BRONZE, SILVER, GOLD, PLATINUM)
*/
CREATE OR REPLACE FUNCTION determine_customer_loyalty_level(p_user_id INTEGER)
RETURNS VARCHAR AS $$
DECLARE
    v_total_orders INTEGER;
    v_loyalty_level VARCHAR(20);
BEGIN
    -- Count completed orders
    SELECT COUNT(*)
    INTO v_total_orders
    FROM orders
    WHERE user_id = p_user_id
      AND status IN ('DELIVERED', 'CONFIRMED', 'PROCESSING', 'SHIPPED');
    
    -- Determine loyalty level based on order count
    IF v_total_orders >= 50 THEN
        v_loyalty_level := 'PLATINUM';
    ELSIF v_total_orders >= 25 THEN
        v_loyalty_level := 'GOLD';
    ELSIF v_total_orders >= 10 THEN
        v_loyalty_level := 'SILVER';
    ELSE
        v_loyalty_level := 'BRONZE';
    END IF;
    
    RETURN v_loyalty_level;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- STEP 4: CREATE STORED PROCEDURES
-- ============================================================================

/*
Stored Procedure: place_order
Purpose: Place a new order with transaction handling (atomicity)
Input: p_user_id, p_cart_items (JSON array), p_shipping_address (TEXT)
Uses: Transactions, error handling, inventory checks
*/
CREATE OR REPLACE PROCEDURE place_order(
    p_user_id INTEGER,
    p_cart_items JSON,
    p_shipping_address TEXT
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_order_id INTEGER;
    v_item JSON;
    v_product_id INTEGER;
    v_quantity INTEGER;
    v_unit_price NUMERIC(10, 2);
    v_subtotal NUMERIC(10, 2);
    v_total_amount NUMERIC(10, 2) := 0;
    v_inventory_available BOOLEAN;
    v_current_stock INTEGER;
BEGIN
    -- Start transaction (implicit in stored procedure)
    
    -- Create order record
    INSERT INTO orders (user_id, shipping_address, total_amount, status)
    VALUES (p_user_id, p_shipping_address, 0, 'PENDING')
    RETURNING order_id INTO v_order_id;
    
    -- Process each cart item
    FOR v_item IN SELECT * FROM json_array_elements(p_cart_items)
    LOOP
        v_product_id := (v_item->>'product_id')::INTEGER;
        v_quantity := (v_item->>'quantity')::INTEGER;
        
        -- Check product availability
        SELECT check_product_availability(v_product_id, v_quantity)
        INTO v_inventory_available;
        
        IF NOT v_inventory_available THEN
            RAISE EXCEPTION 'Insufficient inventory for product_id: %', v_product_id;
        END IF;
        
        -- Get current product price
        SELECT price INTO v_unit_price
        FROM products
        WHERE product_id = v_product_id AND is_active = TRUE;
        
        IF v_unit_price IS NULL THEN
            RAISE EXCEPTION 'Product not found or inactive: %', v_product_id;
        END IF;
        
        -- Calculate subtotal (with discount if any)
        SELECT apply_discount_and_tax(v_unit_price * v_quantity, 0, 0)
        INTO v_subtotal;
        
        -- Insert order item
        INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal)
        VALUES (v_order_id, v_product_id, v_quantity, v_unit_price, v_subtotal);
        
        -- Update inventory (reserve quantity)
        UPDATE inventory
        SET quantity_reserved = quantity_reserved + v_quantity,
            updated_at = CURRENT_TIMESTAMP
        WHERE product_id = v_product_id;
        
        v_total_amount := v_total_amount + v_subtotal;
    END LOOP;
    
    -- Update order total
    UPDATE orders
    SET total_amount = v_total_amount
    WHERE order_id = v_order_id;
    
    -- Clear user's cart
    DELETE FROM cart WHERE user_id = p_user_id;
    
    -- Commit transaction (implicit, or use COMMIT explicitly)
    -- COMMIT;
    
END;
$$;

/*
Stored Procedure: process_payment
Purpose: Process payment for an order (secure payment handling)
Input: p_order_id, p_payment_amount, p_payment_method
Uses: Transactions, validation, status updates
*/
CREATE OR REPLACE PROCEDURE process_payment(
    p_order_id INTEGER,
    p_payment_amount NUMERIC,
    p_payment_method VARCHAR
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_order_total NUMERIC(10, 2);
    v_order_status VARCHAR(20);
BEGIN
    -- Start transaction
    
    -- Get order total and status
    SELECT total_amount, status
    INTO v_order_total, v_order_status
    FROM orders
    WHERE order_id = p_order_id;
    
    IF v_order_total IS NULL THEN
        RAISE EXCEPTION 'Order not found: %', p_order_id;
    END IF;
    
    IF v_order_status != 'PENDING' THEN
        RAISE EXCEPTION 'Order status is not PENDING. Current status: %', v_order_status;
    END IF;
    
    -- Validate payment amount matches order total (allowing small rounding differences)
    IF ABS(p_payment_amount - v_order_total) > 0.01 THEN
        RAISE EXCEPTION 'Payment amount mismatch. Expected: %, Received: %', v_order_total, p_payment_amount;
    END IF;
    
    -- Create payment record
    INSERT INTO payments (order_id, payment_method, payment_amount, payment_status)
    VALUES (p_order_id, p_payment_method, p_payment_amount, 'COMPLETED');
    
    -- Update order status to CONFIRMED
    UPDATE orders
    SET status = 'CONFIRMED'
    WHERE order_id = p_order_id;
    
    -- Update inventory (move from reserved to sold)
    UPDATE inventory i
    SET quantity_in_stock = quantity_in_stock - oi.quantity,
        quantity_reserved = quantity_reserved - oi.quantity,
        updated_at = CURRENT_TIMESTAMP
    FROM order_items oi
    WHERE i.product_id = oi.product_id
      AND oi.order_id = p_order_id;
    
    -- Commit transaction
    -- COMMIT;
    
END;
$$;

/*
Stored Procedure: cancel_order
Purpose: Cancel an order and restore inventory (rollback mechanism)
Input: p_order_id
Uses: Transactions, rollback, inventory restoration
*/
CREATE OR REPLACE PROCEDURE cancel_order(p_order_id INTEGER)
LANGUAGE plpgsql
AS $$
DECLARE
    v_order_status VARCHAR(20);
    v_payment_status VARCHAR(20);
BEGIN
    -- Start transaction
    
    -- Get order status
    SELECT status INTO v_order_status
    FROM orders
    WHERE order_id = p_order_id;
    
    IF v_order_status IS NULL THEN
        RAISE EXCEPTION 'Order not found: %', p_order_id;
    END IF;
    
    IF v_order_status IN ('DELIVERED', 'SHIPPED') THEN
        RAISE EXCEPTION 'Cannot cancel order in status: %', v_order_status;
    END IF;
    
    -- Get payment status
    SELECT payment_status INTO v_payment_status
    FROM payments
    WHERE order_id = p_order_id
    ORDER BY payment_date DESC
    LIMIT 1;
    
    -- If payment was completed, mark as refunded
    IF v_payment_status = 'COMPLETED' THEN
        UPDATE payments
        SET payment_status = 'REFUNDED'
        WHERE order_id = p_order_id AND payment_status = 'COMPLETED';
    END IF;
    
    -- Restore inventory
    UPDATE inventory i
    SET quantity_reserved = GREATEST(0, quantity_reserved - oi.quantity),
        updated_at = CURRENT_TIMESTAMP
    FROM order_items oi
    WHERE i.product_id = oi.product_id
      AND oi.order_id = p_order_id;
    
    -- Update order status
    UPDATE orders
    SET status = 'CANCELLED'
    WHERE order_id = p_order_id;
    
    -- Call restock procedure if needed (optional)
    -- CALL restock_inventory(p_order_id);
    
    -- Commit transaction
    -- COMMIT;
    
END;
$$;

/*
Stored Procedure: restock_inventory
Purpose: Restock inventory when order is cancelled
Input: p_order_id
Uses: Cursor to iterate through order items
*/
CREATE OR REPLACE PROCEDURE restock_inventory(p_order_id INTEGER)
LANGUAGE plpgsql
AS $$
DECLARE
    v_item RECORD;
    v_cursor CURSOR FOR
        SELECT product_id, quantity
        FROM order_items
        WHERE order_id = p_order_id;
BEGIN
    -- Open cursor
    OPEN v_cursor;
    
    -- Loop through order items
    LOOP
        FETCH v_cursor INTO v_item;
        EXIT WHEN NOT FOUND;
        
        -- Restock inventory
        UPDATE inventory
        SET quantity_in_stock = quantity_in_stock + v_item.quantity,
            quantity_reserved = GREATEST(0, quantity_reserved - v_item.quantity),
            last_restocked_at = CURRENT_TIMESTAMP,
            updated_at = CURRENT_TIMESTAMP
        WHERE product_id = v_item.product_id;
        
    END LOOP;
    
    -- Close cursor
    CLOSE v_cursor;
    
END;
$$;

-- ============================================================================
-- STEP 5: CREATE TRIGGERS AND TRIGGER FUNCTIONS
-- ============================================================================

/*
Trigger Function: trgfn_validate_payment_amount
Purpose: Validate payment amount before insert (BEFORE INSERT trigger)
*/
CREATE OR REPLACE FUNCTION trgfn_validate_payment_amount()
RETURNS TRIGGER AS $$
BEGIN
    -- Validate payment amount > 0
    IF NEW.payment_amount <= 0 THEN
        RAISE EXCEPTION 'Payment amount must be greater than 0';
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create BEFORE INSERT trigger on payments
CREATE TRIGGER trg_validate_payment_amount
    BEFORE INSERT ON payments
    FOR EACH ROW
    EXECUTE FUNCTION trgfn_validate_payment_amount();

/*
Trigger Function: trgfn_check_inventory_before_insert
Purpose: Check inventory availability before inserting order item
*/
CREATE OR REPLACE FUNCTION trgfn_check_inventory_before_insert()
RETURNS TRIGGER AS $$
DECLARE
    v_available BOOLEAN;
BEGIN
    -- Check if product is available
    SELECT check_product_availability(NEW.product_id, NEW.quantity)
    INTO v_available;
    
    IF NOT v_available THEN
        RAISE EXCEPTION 'Insufficient inventory for product_id: %', NEW.product_id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create BEFORE INSERT trigger on order_items
CREATE TRIGGER trg_check_inventory_before_insert
    BEFORE INSERT ON order_items
    FOR EACH ROW
    EXECUTE FUNCTION trgfn_check_inventory_before_insert();

/*
Trigger Function: trgfn_update_inventory_after_order
Purpose: Auto-update inventory after order item is inserted
*/
CREATE OR REPLACE FUNCTION trgfn_update_inventory_after_order()
RETURNS TRIGGER AS $$
BEGIN
    -- Reserve inventory when order item is created
    UPDATE inventory
    SET quantity_reserved = quantity_reserved + NEW.quantity,
        updated_at = CURRENT_TIMESTAMP
    WHERE product_id = NEW.product_id;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create AFTER INSERT trigger on order_items
CREATE TRIGGER trg_update_inventory_after_order
    AFTER INSERT ON order_items
    FOR EACH ROW
    EXECUTE FUNCTION trgfn_update_inventory_after_order();

/*
Trigger Function: trgfn_audit_log_insert
Purpose: Create audit log entry when order is inserted
*/
CREATE OR REPLACE FUNCTION trgfn_audit_log_insert()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO audit_logs (
        user_id,
        action_type,
        table_name,
        record_id,
        new_values,
        description
    ) VALUES (
        NEW.user_id,
        'INSERT',
        'orders',
        NEW.order_id,
        jsonb_build_object(
            'order_id', NEW.order_id,
            'user_id', NEW.user_id,
            'total_amount', NEW.total_amount,
            'status', NEW.status
        ),
        'New order created'
    );
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create AFTER INSERT trigger on orders
CREATE TRIGGER trg_audit_log_insert
    AFTER INSERT ON orders
    FOR EACH ROW
    EXECUTE FUNCTION trgfn_audit_log_insert();

/*
Trigger Function: trgfn_audit_order_status_update
Purpose: Track order status changes
*/
CREATE OR REPLACE FUNCTION trgfn_audit_order_status_update()
RETURNS TRIGGER AS $$
BEGIN
    -- Only log if status changed
    IF OLD.status != NEW.status THEN
        INSERT INTO audit_logs (
            user_id,
            action_type,
            table_name,
            record_id,
            old_values,
            new_values,
            description
        ) VALUES (
            NEW.user_id,
            'UPDATE',
            'orders',
            NEW.order_id,
            jsonb_build_object('status', OLD.status),
            jsonb_build_object('status', NEW.status),
            format('Order status changed from %s to %s', OLD.status, NEW.status)
        );
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create AFTER UPDATE trigger on orders
CREATE TRIGGER trg_audit_order_status_update
    AFTER UPDATE ON orders
    FOR EACH ROW
    EXECUTE FUNCTION trgfn_audit_order_status_update();

/*
Trigger Function: trgfn_prevent_delete_completed_orders
Purpose: Prevent deletion of completed orders (BEFORE DELETE trigger)
*/
CREATE OR REPLACE FUNCTION trgfn_prevent_delete_completed_orders()
RETURNS TRIGGER AS $$
BEGIN
    -- Prevent deletion of completed/delivered orders
    IF OLD.status IN ('DELIVERED', 'SHIPPED', 'CONFIRMED') THEN
        RAISE EXCEPTION 'Cannot delete order with status: %. Completed orders cannot be deleted.', OLD.status;
    END IF;
    
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

-- Create BEFORE DELETE trigger on orders
CREATE TRIGGER trg_prevent_delete_completed_orders
    BEFORE DELETE ON orders
    FOR EACH ROW
    EXECUTE FUNCTION trgfn_prevent_delete_completed_orders();

/*
Trigger Function: trgfn_audit_user_login (Manual trigger via application)
Purpose: Log user login events (called from application, not database trigger)
Note: This would typically be called from Django, but we define it for completeness
*/
-- This function is called from Django application code, not as a database trigger

-- ============================================================================
-- STEP 6: CREATE VIEWS
-- ============================================================================

/*
View: customer_order_history
Purpose: Provide a customer-friendly view of order history
*/
CREATE OR REPLACE VIEW customer_order_history AS
SELECT 
    o.order_id,
    o.user_id,
    u.username,
    u.email,
    o.order_date,
    o.status,
    o.total_amount,
    COUNT(oi.product_id) AS item_count,
    o.shipping_address,
    o.shipping_city,
    o.shipping_state,
    o.shipping_zip
FROM orders o
JOIN users u ON o.user_id = u.user_id
LEFT JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id, o.user_id, u.username, u.email, o.order_date, 
         o.status, o.total_amount, o.shipping_address, o.shipping_city, 
         o.shipping_state, o.shipping_zip
ORDER BY o.order_date DESC;

/*
View: product_sales_summary
Purpose: Summary of sales per product (for reporting and analytics)
*/
CREATE OR REPLACE VIEW product_sales_summary AS
SELECT 
    p.product_id,
    p.product_name,
    p.category_id,
    c.category_name,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    SUM(oi.quantity) AS total_quantity_sold,
    SUM(oi.subtotal) AS total_revenue,
    AVG(oi.unit_price) AS avg_unit_price,
    MIN(o.order_date) AS first_sale_date,
    MAX(o.order_date) AS last_sale_date
FROM products p
LEFT JOIN categories c ON p.category_id = c.category_id
LEFT JOIN order_items oi ON p.product_id = oi.product_id
LEFT JOIN orders o ON oi.order_id = o.order_id AND o.status != 'CANCELLED'
GROUP BY p.product_id, p.product_name, p.category_id, c.category_name
ORDER BY total_revenue DESC NULLS LAST;

/*
View: financial_revenue_view
Purpose: Financial revenue summary by order status and date
*/
CREATE OR REPLACE VIEW financial_revenue_view AS
SELECT 
    DATE(o.order_date) AS order_day,
    o.status,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(o.total_amount) AS total_revenue,
    SUM(p.payment_amount) AS total_payments_received,
    AVG(o.total_amount) AS avg_order_value
FROM orders o
LEFT JOIN payments p ON o.order_id = p.order_id AND p.payment_status = 'COMPLETED'
WHERE o.status != 'CANCELLED'
GROUP BY DATE(o.order_date), o.status
ORDER BY order_day DESC, o.status;

/*
View: inventory_status_view
Purpose: Current inventory status with availability alerts
*/
CREATE OR REPLACE VIEW inventory_status_view AS
SELECT 
    i.inventory_id,
    p.product_id,
    p.product_name,
    p.sku,
    i.quantity_in_stock,
    i.quantity_reserved,
    (i.quantity_in_stock - i.quantity_reserved) AS available_quantity,
    i.reorder_level,
    i.max_stock_level,
    CASE 
        WHEN (i.quantity_in_stock - i.quantity_reserved) <= i.reorder_level THEN 'LOW_STOCK'
        WHEN (i.quantity_in_stock - i.quantity_reserved) = 0 THEN 'OUT_OF_STOCK'
        ELSE 'IN_STOCK'
    END AS stock_status,
    i.last_restocked_at,
    i.updated_at
FROM inventory i
JOIN products p ON i.product_id = p.product_id
WHERE p.is_active = TRUE
ORDER BY stock_status, available_quantity;

-- ============================================================================
-- STEP 7: GRANT PERMISSIONS (Optional - adjust based on user roles)
-- ============================================================================

-- Grant permissions to application user (adjust as needed)
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ecommerce_app;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ecommerce_app;

-- ============================================================================
-- END OF SCHEMA SCRIPT
-- ============================================================================











