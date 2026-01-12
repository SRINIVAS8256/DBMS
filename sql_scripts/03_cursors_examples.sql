/*
================================================================================
CURSOR EXAMPLES FOR ADVANCED DBMS CONCEPTS
================================================================================
This script demonstrates cursor usage for:
1. Daily sales reports
2. Monthly revenue per product
3. Update loyalty points for customers
================================================================================
*/

-- ============================================================================
-- CURSOR EXAMPLE 1: Generate Daily Sales Report
-- Purpose: Iterate through orders to calculate daily sales totals
-- ============================================================================

CREATE OR REPLACE FUNCTION generate_daily_sales_report(p_report_date DATE)
RETURNS TABLE (
    order_id INTEGER,
    customer_name VARCHAR,
    order_total NUMERIC,
    item_count BIGINT,
    order_status VARCHAR
) AS $$
DECLARE
    v_order RECORD;
    v_cursor CURSOR FOR
        SELECT 
            o.order_id,
            u.first_name || ' ' || u.last_name AS customer_name,
            o.total_amount,
            o.status,
            COUNT(oi.product_id) AS item_count
        FROM orders o
        JOIN users u ON o.user_id = u.user_id
        LEFT JOIN order_items oi ON o.order_id = oi.order_id
        WHERE DATE(o.order_date) = p_report_date
          AND o.status != 'CANCELLED'
        GROUP BY o.order_id, u.first_name, u.last_name, o.total_amount, o.status
        ORDER BY o.order_id;
BEGIN
    -- Open cursor
    OPEN v_cursor;
    
    LOOP
        -- Fetch next row from cursor
        FETCH v_cursor INTO v_order;
        
        -- Exit loop when no more rows
        EXIT WHEN NOT FOUND;
        
        -- Return row
        order_id := v_order.order_id;
        customer_name := v_order.customer_name;
        order_total := v_order.total_amount;
        item_count := v_order.item_count;
        order_status := v_order.status;
        RETURN NEXT;
    END LOOP;
    
    -- Close cursor
    CLOSE v_cursor;
    
    RETURN;
END;
$$ LANGUAGE plpgsql;

-- Example usage:
-- SELECT * FROM generate_daily_sales_report('2024-01-15');

-- ============================================================================
-- CURSOR EXAMPLE 2: Calculate Monthly Revenue Per Product
-- Purpose: Iterate through order_items to calculate monthly revenue by product
-- ============================================================================

CREATE OR REPLACE FUNCTION calculate_monthly_revenue_per_product(
    p_year INTEGER,
    p_month INTEGER
)
RETURNS TABLE (
    product_id INTEGER,
    product_name VARCHAR,
    total_quantity_sold INTEGER,
    total_revenue NUMERIC,
    order_count BIGINT
) AS $$
DECLARE
    v_item RECORD;
    v_current_product_id INTEGER := NULL;
    v_total_qty INTEGER := 0;
    v_total_rev NUMERIC := 0;
    v_order_cnt BIGINT := 0;
    
    v_cursor CURSOR FOR
        SELECT 
            oi.product_id,
            p.product_name,
            oi.quantity,
            oi.subtotal,
            oi.order_id
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN orders o ON oi.order_id = o.order_id
        WHERE EXTRACT(YEAR FROM o.order_date) = p_year
          AND EXTRACT(MONTH FROM o.order_date) = p_month
          AND o.status != 'CANCELLED'
        ORDER BY oi.product_id, oi.order_id;
BEGIN
    -- Open cursor
    OPEN v_cursor;
    
    LOOP
        -- Fetch next row
        FETCH v_cursor INTO v_item;
        EXIT WHEN NOT FOUND;
        
        -- Check if we've moved to a new product
        IF v_current_product_id IS NULL OR v_current_product_id != v_item.product_id THEN
            -- If we have accumulated data, return it
            IF v_current_product_id IS NOT NULL THEN
                product_id := v_current_product_id;
                product_name := (SELECT product_name FROM products WHERE product_id = v_current_product_id);
                total_quantity_sold := v_total_qty;
                total_revenue := v_total_rev;
                order_count := v_order_cnt;
                RETURN NEXT;
            END IF;
            
            -- Start new product accumulation
            v_current_product_id := v_item.product_id;
            v_total_qty := 0;
            v_total_rev := 0;
            v_order_cnt := 0;
        END IF;
        
        -- Accumulate values for current product
        v_total_qty := v_total_qty + v_item.quantity;
        v_total_rev := v_total_rev + v_item.subtotal;
        v_order_cnt := v_order_cnt + 1;
    END LOOP;
    
    -- Return last product's data
    IF v_current_product_id IS NOT NULL THEN
        product_id := v_current_product_id;
        product_name := (SELECT product_name FROM products WHERE product_id = v_current_product_id);
        total_quantity_sold := v_total_qty;
        total_revenue := v_total_rev;
        order_count := v_order_cnt;
        RETURN NEXT;
    END IF;
    
    -- Close cursor
    CLOSE v_cursor;
    
    RETURN;
END;
$$ LANGUAGE plpgsql;

-- Example usage:
-- SELECT * FROM calculate_monthly_revenue_per_product(2024, 1);

-- ============================================================================
-- CURSOR EXAMPLE 3: Update Loyalty Points for All Customers
-- Purpose: Iterate through customers and update their loyalty status
-- Note: This assumes we have a loyalty_points column (would need to add to users table)
-- For this example, we'll use a temporary table or just demonstrate the concept
-- ============================================================================

-- First, let's add a loyalty_points column to users table (if not exists)
-- ALTER TABLE users ADD COLUMN IF NOT EXISTS loyalty_points INTEGER DEFAULT 0;
-- ALTER TABLE users ADD COLUMN IF NOT EXISTS loyalty_level VARCHAR(20) DEFAULT 'BRONZE';

-- Function to update loyalty points based on order history
CREATE OR REPLACE FUNCTION update_customer_loyalty_points()
RETURNS TABLE (
    user_id INTEGER,
    username VARCHAR,
    previous_level VARCHAR,
    new_level VARCHAR,
    total_orders INTEGER,
    loyalty_points INTEGER
) AS $$
DECLARE
    v_user RECORD;
    v_order_count INTEGER;
    v_loyalty_level VARCHAR;
    v_points INTEGER;
    v_prev_level VARCHAR;
    
    v_cursor CURSOR FOR
        SELECT DISTINCT u.user_id, u.username, u.loyalty_level
        FROM users u
        JOIN orders o ON u.user_id = o.user_id
        WHERE o.status IN ('DELIVERED', 'CONFIRMED', 'PROCESSING', 'SHIPPED');
BEGIN
    -- Open cursor
    OPEN v_cursor;
    
    LOOP
        -- Fetch next customer
        FETCH v_cursor INTO v_user;
        EXIT WHEN NOT FOUND;
        
        -- Count completed orders for this customer
        SELECT COUNT(*)
        INTO v_order_count
        FROM orders
        WHERE user_id = v_user.user_id
          AND status IN ('DELIVERED', 'CONFIRMED', 'PROCESSING', 'SHIPPED');
        
        -- Calculate loyalty points (1 point per dollar spent, 10 points per order)
        SELECT COALESCE(SUM(total_amount), 0)::INTEGER + (v_order_count * 10)
        INTO v_points
        FROM orders
        WHERE user_id = v_user.user_id
          AND status IN ('DELIVERED', 'CONFIRMED', 'PROCESSING', 'SHIPPED');
        
        -- Determine loyalty level
        v_loyalty_level := determine_customer_loyalty_level(v_user.user_id);
        v_prev_level := COALESCE(v_user.loyalty_level, 'BRONZE');
        
        -- Update user's loyalty information (if columns exist)
        -- UPDATE users 
        -- SET loyalty_points = v_points,
        --     loyalty_level = v_loyalty_level
        -- WHERE user_id = v_user.user_id;
        
        -- Return result
        user_id := v_user.user_id;
        username := v_user.username;
        previous_level := v_prev_level;
        new_level := v_loyalty_level;
        total_orders := v_order_count;
        loyalty_points := v_points;
        RETURN NEXT;
    END LOOP;
    
    -- Close cursor
    CLOSE v_cursor;
    
    RETURN;
END;
$$ LANGUAGE plpgsql;

-- Example usage:
-- SELECT * FROM update_customer_loyalty_points();

-- ============================================================================
-- CURSOR EXAMPLE 4: Restock Low Inventory Items (Using Cursor)
-- Purpose: Iterate through low stock items and generate restock recommendations
-- ============================================================================

CREATE OR REPLACE FUNCTION generate_restock_recommendations()
RETURNS TABLE (
    product_id INTEGER,
    product_name VARCHAR,
    current_stock INTEGER,
    reserved_quantity INTEGER,
    available_quantity INTEGER,
    reorder_level INTEGER,
    recommended_order_quantity INTEGER
) AS $$
DECLARE
    v_inventory RECORD;
    
    v_cursor CURSOR FOR
        SELECT 
            i.product_id,
            p.product_name,
            i.quantity_in_stock,
            i.quantity_reserved,
            (i.quantity_in_stock - i.quantity_reserved) AS available_qty,
            i.reorder_level,
            COALESCE(i.max_stock_level, i.reorder_level * 5) AS max_stock
        FROM inventory i
        JOIN products p ON i.product_id = p.product_id
        WHERE p.is_active = TRUE
          AND (i.quantity_in_stock - i.quantity_reserved) <= i.reorder_level
        ORDER BY (i.quantity_in_stock - i.quantity_reserved) ASC;
BEGIN
    -- Open cursor
    OPEN v_cursor;
    
    LOOP
        -- Fetch next inventory item
        FETCH v_cursor INTO v_inventory;
        EXIT WHEN NOT FOUND;
        
        -- Calculate recommended order quantity
        -- Order enough to reach max_stock_level
        product_id := v_inventory.product_id;
        product_name := v_inventory.product_name;
        current_stock := v_inventory.quantity_in_stock;
        reserved_quantity := v_inventory.quantity_reserved;
        available_quantity := v_inventory.available_qty;
        reorder_level := v_inventory.reorder_level;
        recommended_order_quantity := GREATEST(
            v_inventory.max_stock - v_inventory.quantity_in_stock,
            v_inventory.reorder_level * 2
        );
        
        RETURN NEXT;
    END LOOP;
    
    -- Close cursor
    CLOSE v_cursor;
    
    RETURN;
END;
$$ LANGUAGE plpgsql;

-- Example usage:
-- SELECT * FROM generate_restock_recommendations();

-- ============================================================================
-- END OF CURSOR EXAMPLES
-- ============================================================================











