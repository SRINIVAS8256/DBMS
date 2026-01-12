# DBMS Concepts Quick Reference

## For Viva/Examination

### 1. TRIGGERS

**What are Triggers?**
Database objects that automatically execute when certain events occur (INSERT, UPDATE, DELETE).

**Our Triggers:**

| Trigger Name | Type | Table | Purpose |
|-------------|------|-------|---------|
| `trg_validate_payment_amount` | BEFORE INSERT | payments | Validates payment > 0 |
| `trg_check_inventory_before_insert` | BEFORE INSERT | order_items | Checks stock availability |
| `trg_update_inventory_after_order` | AFTER INSERT | order_items | Auto-updates inventory |
| `trg_audit_log_insert` | AFTER INSERT | orders | Creates audit log |
| `trg_audit_order_status_update` | AFTER UPDATE | orders | Tracks status changes |
| `trg_prevent_delete_completed_orders` | BEFORE DELETE | orders | Prevents deletion |

**Location**: `sql_scripts/01_schema.sql`

---

### 2. STORED PROCEDURES

**What are Stored Procedures?**
Pre-compiled SQL code stored in database, can be called with parameters.

**Our Procedures:**

| Procedure | Parameters | Purpose |
|-----------|-----------|---------|
| `place_order` | user_id, cart_items (JSON), shipping_address | Place order atomically |
| `process_payment` | order_id, payment_amount, payment_method | Process payment securely |
| `cancel_order` | order_id | Cancel order with rollback |
| `restock_inventory` | order_id | Restock using cursor |

**Location**: `sql_scripts/01_schema.sql`

**Django Usage**: `ecommerce/db_utils.py`

---

### 3. FUNCTIONS

**What are Functions?**
Reusable SQL code that returns a value.

**Our Functions:**

| Function | Returns | Purpose |
|----------|---------|---------|
| `calculate_order_total(order_id)` | NUMERIC | Calculate order total |
| `apply_discount_and_tax(...)` | NUMERIC | Apply discount and tax |
| `check_product_availability(...)` | BOOLEAN | Check stock availability |
| `determine_customer_loyalty_level(user_id)` | VARCHAR | Get loyalty level |

**Location**: `sql_scripts/01_schema.sql`

---

### 4. CURSORS

**What are Cursors?**
Database objects that allow row-by-row processing of result sets.

**Our Cursor Examples:**

| Function | Purpose | Uses Cursor For |
|----------|---------|----------------|
| `generate_daily_sales_report(date)` | Daily sales report | Iterate through orders |
| `calculate_monthly_revenue_per_product(year, month)` | Monthly revenue | Aggregate by product |
| `update_customer_loyalty_points()` | Update loyalty | Process each customer |
| `generate_restock_recommendations()` | Restock alerts | Process inventory items |

**Location**: `sql_scripts/03_cursors_examples.sql`

---

### 5. TRANSACTIONS

**What are Transactions?**
Group of operations that execute as a single unit (all succeed or all fail).

**ACID Properties:**

- **Atomicity**: All or nothing
- **Consistency**: Valid state maintained
- **Isolation**: Concurrent transactions don't interfere
- **Durability**: Committed changes are permanent

**Example**: `place_order` procedure uses transactions to ensure order creation is atomic.

**Location**: Stored procedures in `sql_scripts/01_schema.sql`

---

### 6. VIEWS

**What are Views?**
Virtual tables (no physical storage) created from queries on base tables.

**Our Views:**

| View | Purpose | Tables Joined |
|------|---------|---------------|
| `customer_order_history` | Order history for customers | orders, users, order_items |
| `product_sales_summary` | Sales summary per product | products, categories, order_items, orders |
| `financial_revenue_view` | Financial reporting | orders, payments |
| `inventory_status_view` | Inventory alerts | inventory, products |

**Location**: `sql_scripts/01_schema.sql`

**Usage**: `SELECT * FROM customer_order_history WHERE user_id = 1;`

---

### 7. INDEXES

**What are Indexes?**
Data structures (usually B-trees) that speed up data retrieval.

**Our Indexes:**

| Index | Table | Columns | Purpose |
|-------|-------|---------|---------|
| `idx_users_email` | users | email | Fast login lookups |
| `idx_products_category_active` | products | category_id, is_active | Filter active products by category |
| `idx_orders_user_date` | orders | user_id, order_date | Fast order history queries |
| `idx_order_items_order_product` | order_items | order_id, product_id | Join optimization |

**Total Indexes**: 25+

**Location**: `sql_scripts/01_schema.sql` (after each table definition)

---

### 8. CONSTRAINTS

**What are Constraints?**
Rules that enforce data integrity.

**Types Used:**

1. **CHECK Constraints**: Validate data values
   - `chk_product_price CHECK (price > 0)`
   - `chk_order_status CHECK (status IN (...))`

2. **UNIQUE Constraints**: Ensure uniqueness
   - `UNIQUE(email)` on users
   - `UNIQUE(sku)` on products

3. **FOREIGN KEY Constraints**: Maintain referential integrity
   - `ON DELETE CASCADE` for dependent records
   - `ON DELETE RESTRICT` for critical records

**Location**: `sql_scripts/01_schema.sql` (in table definitions)

---

### 9. CONCURRENCY CONTROL

**What is Concurrency Control?**
Managing simultaneous access to database to prevent conflicts.

**Techniques Used:**

1. **Row-Level Locking**: Lock specific rows during updates
2. **Transaction Isolation**: Isolate concurrent transactions
3. **Pessimistic Locking**: Lock before update (used in inventory)

**Example**: Two users buying last item - second transaction waits for first to complete.

**Location**: Stored procedures handle concurrency

---

### 10. AUDIT LOGGING

**What is Audit Logging?**
Recording all database activities for security and compliance.

**Our Implementation:**

- Table: `audit_logs`
- Fields: action_type, table_name, record_id, old_values, new_values, user_id, ip_address
- Triggered by: Database triggers and application code
- Purpose: Security, compliance, debugging

**Location**: `sql_scripts/01_schema.sql` (audit_logs table), `ecommerce/models.py` (AuditLog model)

---

### 11. BCNF (Boyce-Codd Normal Form)

**What is BCNF?**
A table is in BCNF if every determinant is a candidate key.

**Our Design:**
- All tables normalized to BCNF
- No partial dependencies
- No transitive dependencies
- Eliminates redundancy

**Example**: `order_items` has composite primary key (order_id, product_id), preventing partial dependencies.

---

### 12. RBAC (Role-Based Access Control)

**What is RBAC?**
Access control based on user roles.

**Our Implementation:**

**Database Level:**
- `roles` table: ADMIN, SELLER, CUSTOMER
- `user_roles` table: Many-to-many relationship
- Foreign key constraints enforce integrity

**Application Level:**
- Django decorator: `@role_required('ADMIN', 'SELLER')`
- Function: `get_user_roles(user_id)`
- Views check roles before allowing access

**Location**: 
- Database: `sql_scripts/01_schema.sql`
- Application: `ecommerce/decorators.py`, `ecommerce/views.py`

---

## Common Viva Questions

### Q: Why use triggers instead of application code?
**A**: Triggers ensure data consistency at database level, even if application code has bugs. They're automatic and can't be bypassed.

### Q: When to use cursors vs set-based operations?
**A**: Cursors for complex row-by-row logic that can't be done with aggregates. Set-based operations are faster for simple queries.

### Q: Explain transaction handling in place_order procedure.
**A**: Uses BEGIN TRANSACTION, performs all operations (create order, add items, update inventory), then COMMIT. If any operation fails, ROLLBACK ensures atomicity.

### Q: How do indexes improve performance?
**A**: Create B-tree structures that allow O(log n) lookups instead of O(n) table scans. Trade-off: Slightly slower INSERT/UPDATE due to index maintenance.

### Q: What's the difference between a view and a table?
**A**: Table stores data physically. View is a virtual table (stored query) that doesn't store data but presents it from underlying tables.

---

## Quick Statistics

- **Tables**: 12
- **Triggers**: 7
- **Stored Procedures**: 4
- **Functions**: 4
- **Views**: 4
- **Indexes**: 25+
- **Constraints**: 30+

---

**File Locations Summary:**

- Schema: `sql_scripts/01_schema.sql`
- Sample Data: `sql_scripts/02_sample_data.sql`
- Cursors: `sql_scripts/03_cursors_examples.sql`
- Django Models: `ecommerce/models.py`
- Django Views: `ecommerce/views.py`
- Database Utils: `ecommerce/db_utils.py`










