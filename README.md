# Advanced E-Commerce Management System

## DBMS Final Year Project

A comprehensive, production-level E-Commerce Management System demonstrating advanced Database Management System (DBMS) concepts with Django backend and interactive web interface.

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Features](#features)
3. [Technology Stack](#technology-stack)
4. [Database Design](#database-design)
5. [Advanced DBMS Concepts Implemented](#advanced-dbms-concepts-implemented)
6. [Installation Guide](#installation-guide)
7. [Project Structure](#project-structure)
8. [Usage Instructions](#usage-instructions)
9. [Academic Concepts Explained](#academic-concepts-explained)
10. [Screenshots & Demo](#screenshots--demo)

---

## 🎯 Project Overview

This project demonstrates a complete E-Commerce platform with:
- **Role-Based Access Control (RBAC)** - Admin, Seller, and Customer roles
- **Secure Authentication** - Password hashing and session management
- **Advanced SQL Features** - Triggers, Stored Procedures, Functions, Cursors, Views, Transactions
- **Full CRUD Operations** - Product management, order processing, inventory control
- **Interactive UI** - Modern, responsive web interface with Bootstrap 5

---

## ✨ Features

### Customer Features
- User registration and login
- Browse and search products
- View product details and reviews
- Add products to cart
- Checkout and payment processing
- Order history and tracking
- Product reviews and ratings

### Admin Features
- Dashboard with statistics
- Product management
- Order management and status updates
- User management
- Audit log viewing
- Sales reports and analytics

### Seller Features
- Product management
- Inventory control
- Sales reports
- Order viewing

---

## 🛠 Technology Stack

### Backend
- **Python 3.8+**
- **Django 4.2** - Web framework
- **PostgreSQL/MySQL** - Relational database
- **Django ORM + Raw SQL** - Database operations

### Frontend
- **HTML5, CSS3, JavaScript**
- **Bootstrap 5** - UI framework
- **Bootstrap Icons** - Icon library

### Database Tools
- **pgAdmin** (for PostgreSQL)
- **MySQL Workbench** (for MySQL)

---

## 🗄 Database Design

### Normalization Level: **BCNF (Boyce-Codd Normal Form)**

The database is fully normalized to BCNF, ensuring:
- No functional dependencies (except those on primary keys)
- Elimination of redundancy
- Data integrity and consistency

### Database Schema

#### Core Tables

1. **users** - User authentication and profile information
2. **roles** - RBAC role definitions (ADMIN, SELLER, CUSTOMER)
3. **user_roles** - Many-to-many relationship between users and roles
4. **categories** - Product categories (with hierarchical support)
5. **products** - Product information
6. **inventory** - Stock tracking
7. **cart** - Shopping cart items
8. **orders** - Customer orders
9. **order_items** - Items within orders
10. **payments** - Payment transactions
11. **reviews** - Product reviews and ratings
12. **audit_logs** - Security audit trail

---

## 🎓 Advanced DBMS Concepts Implemented

### 1. **TRIGGERS** (Database-Level Automation)

#### BEFORE INSERT Triggers
- **`trg_validate_payment_amount`** - Validates payment amount > 0 before insertion
- **`trg_check_inventory_before_insert`** - Checks inventory availability before order item creation

#### AFTER INSERT Triggers
- **`trg_update_inventory_after_order`** - Auto-updates inventory stock when order items are inserted
- **`trg_audit_log_insert`** - Creates audit log entries when orders are created

#### AFTER UPDATE Triggers
- **`trg_audit_order_status_update`** - Tracks order status changes in audit logs

#### BEFORE DELETE Triggers
- **`trg_prevent_delete_completed_orders`** - Prevents deletion of completed/delivered orders

**Location**: `sql_scripts/01_schema.sql` (Lines 400-600)

---

### 2. **STORED PROCEDURES** (Complex Business Logic)

#### `place_order(user_id, cart_items, shipping_address)`
- **Purpose**: Atomically place an order with transaction handling
- **Features**:
  - Validates inventory availability
  - Creates order and order_items
  - Reserves inventory
  - Clears cart
  - Uses transaction (COMMIT/ROLLBACK)

#### `process_payment(order_id, payment_amount, payment_method)`
- **Purpose**: Process payment securely
- **Features**:
  - Validates payment amount matches order total
  - Creates payment record
  - Updates order status
  - Updates inventory (moves from reserved to sold)

#### `cancel_order(order_id)`
- **Purpose**: Cancel order with rollback mechanism
- **Features**:
  - Validates order can be cancelled
  - Marks payment as refunded (if exists)
  - Restores inventory
  - Updates order status

#### `restock_inventory(order_id)`
- **Purpose**: Restock inventory using cursor (see Cursors section)

**Location**: `sql_scripts/01_schema.sql` (Lines 200-400)

---

### 3. **FUNCTIONS** (Reusable Calculations)

#### `calculate_order_total(order_id)`
- **Purpose**: Calculate total amount for an order
- **Returns**: NUMERIC

#### `apply_discount_and_tax(base_amount, discount_percent, tax_rate)`
- **Purpose**: Apply discount and tax calculations
- **Returns**: NUMERIC (final amount)

#### `check_product_availability(product_id, quantity)`
- **Purpose**: Check if product has sufficient stock
- **Returns**: BOOLEAN

#### `determine_customer_loyalty_level(user_id)`
- **Purpose**: Determine customer loyalty level based on order count
- **Returns**: VARCHAR (BRONZE, SILVER, GOLD, PLATINUM)

**Location**: `sql_scripts/01_schema.sql` (Lines 150-200)

---

### 4. **CURSORS** (Row-by-Row Processing)

#### `generate_daily_sales_report(report_date)`
- **Purpose**: Iterate through orders to generate daily sales reports
- **Uses**: CURSOR to fetch and process each order row

#### `calculate_monthly_revenue_per_product(year, month)`
- **Purpose**: Calculate monthly revenue per product
- **Uses**: CURSOR to iterate through order_items and aggregate

#### `update_customer_loyalty_points()`
- **Purpose**: Update loyalty points for all customers
- **Uses**: CURSOR to process each customer

#### `generate_restock_recommendations()`
- **Purpose**: Generate restock recommendations for low stock items
- **Uses**: CURSOR to iterate through inventory items

**Location**: `sql_scripts/03_cursors_examples.sql`

---

### 5. **TRANSACTIONS** (ACID Properties)

#### Atomicity
- **Example**: `place_order` stored procedure
  - All order operations succeed or fail together
  - Uses `BEGIN TRANSACTION` and `COMMIT/ROLLBACK`

#### Consistency
- Database constraints ensure data consistency
- Foreign key constraints prevent orphaned records

#### Isolation
- Transactions are isolated from each other
- Row-level locking prevents race conditions in inventory updates

#### Durability
- Committed transactions are permanent
- Audit logs ensure transaction history

**Location**: Stored procedures in `sql_scripts/01_schema.sql`

---

### 6. **VIEWS** (Virtual Tables)

#### `customer_order_history`
- **Purpose**: Customer-friendly view of order history
- **Combines**: orders, users, order_items tables

#### `product_sales_summary`
- **Purpose**: Summary of sales per product
- **Used for**: Reporting and analytics

#### `financial_revenue_view`
- **Purpose**: Financial revenue summary by order status and date
- **Used for**: Financial reporting

#### `inventory_status_view`
- **Purpose**: Current inventory status with availability alerts
- **Used for**: Inventory management

**Location**: `sql_scripts/01_schema.sql` (Lines 600-700)

---

### 7. **INDEXES** (Performance Optimization)

#### B-Tree Indexes
- **Email index**: `idx_users_email` - Fast login lookups
- **Product search**: `idx_products_name`, `idx_products_category`
- **Order queries**: `idx_orders_user_date` - Composite index

#### Composite Indexes
- `idx_products_category_active` - (category_id, is_active)
- `idx_order_items_order_product` - (order_id, product_id)

#### EXPLAIN Plan Analysis
- All indexes are optimized for common query patterns
- Composite indexes reduce table scans

**Location**: `sql_scripts/01_schema.sql` (Index definitions after each table)

---

### 8. **CONSTRAINTS** (Data Integrity)

#### CHECK Constraints
- **Price validation**: `chk_product_price CHECK (price > 0)`
- **Quantity validation**: `chk_cart_quantity CHECK (quantity > 0)`
- **Email format**: `chk_email_format` (regex validation)
- **Status validation**: `chk_order_status` (enum check)

#### UNIQUE Constraints
- **Email uniqueness**: `UNIQUE(email)` on users table
- **SKU uniqueness**: `UNIQUE(sku)` on products table

#### FOREIGN KEY Constraints
- **CASCADE rules**: `ON DELETE CASCADE` for dependent records
- **RESTRICT rules**: `ON DELETE RESTRICT` for critical records
- **SET NULL rules**: `ON DELETE SET NULL` for optional references

**Location**: `sql_scripts/01_schema.sql` (Table definitions)

---

### 9. **CONCURRENCY CONTROL** (Race Condition Prevention)

#### Row-Level Locking
- Inventory updates use row-level locks
- Prevents race conditions during concurrent purchases

#### Isolation Levels
- Default isolation level ensures consistency
- Transaction isolation prevents dirty reads

#### Example Scenario
```
Two users simultaneously purchase the last item:
1. Both transactions start
2. First transaction locks inventory row
3. Second transaction waits for lock
4. First transaction completes, updates stock
5. Second transaction sees updated stock, fails gracefully
```

**Location**: Stored procedures handle concurrency via transactions

---

### 10. **AUDIT LOGGING** (Security & Compliance)

#### Audit Logs Table
- Tracks all sensitive operations
- Stores: user_id, action_type, table_name, record_id, old_values, new_values

#### Triggered Audit Logs
- **INSERT operations**: Logged via `trg_audit_log_insert`
- **UPDATE operations**: Logged via `trg_audit_order_status_update`
- **LOGIN events**: Logged via Django application code

#### Audit Log Fields
- `action_type`: INSERT, UPDATE, DELETE, LOGIN, LOGOUT
- `old_values`: JSONB (previous values)
- `new_values`: JSONB (new values)
- `ip_address`: User's IP address
- `user_agent`: Browser information

**Location**: `ecommerce/models.py` (AuditLog model), `sql_scripts/01_schema.sql` (audit_logs table)

---

### 11. **BACKUP & RECOVERY** (Conceptual)

#### Backup Strategies
1. **Full Backup**: Complete database backup
2. **Incremental Backup**: Changes since last backup
3. **Point-in-Time Recovery**: Restore to specific timestamp

#### Recovery Mechanisms
- **Transaction Log**: All transactions logged for recovery
- **Rollback**: Undo uncommitted transactions
- **Rollforward**: Reapply committed transactions

#### Implementation Notes
- Use `pg_dump` (PostgreSQL) or `mysqldump` (MySQL) for backups
- Store backups in secure location
- Test recovery procedures regularly

---

## 📦 Installation Guide

### Prerequisites
- Python 3.8 or higher
- PostgreSQL 12+ (or MySQL 8.0+)
- pip (Python package manager)

### Step 1: Clone Repository
```bash
git clone <repository-url>
cd DBMS
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Database Setup

#### PostgreSQL
1. Create database:
```sql
CREATE DATABASE ecommerce_dbms;
```

2. Run schema script:
```bash
psql -U postgres -d ecommerce_dbms -f sql_scripts/01_schema.sql
```

3. Insert sample data:
```bash
psql -U postgres -d ecommerce_dbms -f sql_scripts/02_sample_data.sql
```

4. Add cursor examples:
```bash
psql -U postgres -d ecommerce_dbms -f sql_scripts/03_cursors_examples.sql
```

#### MySQL
1. Create database:
```sql
CREATE DATABASE ecommerce_dbms;
```

2. Update schema script for MySQL syntax (replace SERIAL with AUTO_INCREMENT, etc.)
3. Run scripts using MySQL client

### Step 5: Configure Django Settings

Edit `ecommerce_project/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',  # or 'django.db.backends.mysql'
        'NAME': 'ecommerce_dbms',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',  # or '3306' for MySQL
    }
}
```

### Step 6: Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 7: Create Superuser
```bash
python manage.py createsuperuser
```

### Step 8: Run Development Server
```bash
python manage.py runserver
```

Access the application at: `http://127.0.0.1:8000`

---

## 📁 Project Structure

```
DBMS/
├── ecommerce/                          # Main Django app
│   ├── __init__.py
│   ├── models.py                       # Django models
│   ├── views.py                        # View functions
│   ├── urls.py                         # URL routing
│   ├── forms.py                        # Django forms
│   ├── admin.py                        # Django admin config
│   ├── decorators.py                   # RBAC decorators
│   ├── db_utils.py                     # Raw SQL utilities
│   ├── context_processors.py           # Template context
│   ├── templatetags/                   # Custom template tags
│   │   ├── __init__.py
│   │   └── math_filters.py
│   └── migrations/                     # Database migrations
│
├── ecommerce_project/                  # Django project settings
│   ├── settings.py                     # Django configuration
│   ├── urls.py                         # Root URL config
│   ├── wsgi.py
│   └── asgi.py
│
├── templates/                          # HTML templates
│   ├── base.html                       # Base template
│   └── ecommerce/
│       ├── login.html
│       ├── register.html
│       ├── home.html
│       ├── product_detail.html
│       ├── cart.html
│       ├── checkout.html
│       ├── order_history.html
│       ├── admin/
│       │   ├── dashboard.html
│       │   ├── products.html
│       │   ├── orders.html
│       │   ├── users.html
│       │   ├── audit_logs.html
│       │   └── reports.html
│       └── seller/
│           ├── dashboard.html
│           ├── products.html
│           ├── inventory.html
│           └── sales.html
│
├── static/                             # Static files
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
│
├── sql_scripts/                        # SQL scripts
│   ├── 01_schema.sql                   # Database schema
│   ├── 02_sample_data.sql              # Sample data
│   └── 03_cursors_examples.sql         # Cursor examples
│
├── manage.py                           # Django management script
├── requirements.txt                    # Python dependencies
└── README.md                           # This file
```

---

## 🚀 Usage Instructions

### For Customers

1. **Register Account**
   - Navigate to "Register"
   - Fill in details
   - Account is created with CUSTOMER role

2. **Browse Products**
   - View products on homepage
   - Use search and category filters
   - Click product for details

3. **Add to Cart**
   - Select quantity
   - Click "Add to Cart"
   - Inventory is checked (trigger)

4. **Checkout**
   - Review cart items
   - Enter shipping address
   - Place order (stored procedure: `place_order`)

5. **Payment**
   - Select payment method
   - Process payment (stored procedure: `process_payment`)

6. **View Orders**
   - Check order history
   - View order details
   - Cancel pending orders (stored procedure: `cancel_order`)

### For Admins

1. **Login** with admin account
2. **Dashboard** shows statistics and recent orders
3. **Manage Products**: View, activate/deactivate, delete products
4. **Manage Orders**: Update order status, view details
5. **View Audit Logs**: Monitor all system activities
6. **View Reports**: Sales reports and analytics

### For Sellers

1. **Login** with seller account
2. **Add Products**: Create new products
3. **Manage Inventory**: Update stock levels
4. **View Sales**: Sales reports and statistics

---

## 📚 Academic Concepts Explained

### BCNF (Boyce-Codd Normal Form)

**Definition**: A table is in BCNF if and only if every determinant is a candidate key.

**Our Implementation**:
- All tables are normalized to BCNF
- No partial dependencies
- No transitive dependencies
- All attributes fully functionally depend on primary keys

**Example**: The `order_items` table has a composite primary key (order_id, product_id), ensuring no partial dependencies.

---

### Triggers vs Stored Procedures

**Triggers**:
- Automatically executed on database events
- Cannot be called explicitly
- Example: Auto-update inventory on order insertion

**Stored Procedures**:
- Called explicitly by application code
- Can have parameters and return values
- Example: `place_order()` procedure called from Django views

---

### Transactions and ACID Properties

**Atomicity**: All operations in a transaction succeed or fail together
**Consistency**: Database remains in valid state
**Isolation**: Concurrent transactions don't interfere
**Durability**: Committed changes are permanent

**Our Implementation**: The `place_order` stored procedure demonstrates atomicity - if inventory check fails, entire order creation is rolled back.

---

### Cursors vs Set-Based Operations

**Cursors**: Process rows one by one
- Used for: Complex row-by-row logic
- Example: `generate_daily_sales_report()` iterates through orders

**Set-Based Operations**: Process entire result sets
- Generally faster
- Example: `SELECT SUM(total_amount) FROM orders`

**When to Use Cursors**: When you need row-by-row processing with complex logic that cannot be done with aggregate functions.

---

### Views vs Tables

**Views**: Virtual tables (no physical storage)
- Used for: Simplifying queries, security, abstraction
- Example: `customer_order_history` view combines multiple tables

**Tables**: Physical storage
- Used for: Actual data storage
- Example: `orders`, `products` tables

---

### Indexes and Performance

**Purpose**: Speed up queries by creating data structures (usually B-trees)

**Our Indexes**:
- Email index: Fast login lookups
- Composite indexes: Optimize multi-column queries
- Foreign key indexes: Speed up joins

**Trade-off**: Indexes speed up SELECT but slow down INSERT/UPDATE (additional maintenance)

---

## 🎨 Screenshots & Demo

### Key Features Demonstrated

1. **Product Browsing** - Search, filter, view details
2. **Shopping Cart** - Add/remove items
3. **Order Processing** - Checkout, payment, order tracking
4. **Admin Dashboard** - Statistics, management tools
5. **Audit Logs** - Security and compliance tracking
6. **Reports** - Sales analytics and insights

---

## 🔐 Security Features

1. **Password Hashing**: Django's PBKDF2 password hasher
2. **SQL Injection Prevention**: Django ORM parameterized queries
3. **CSRF Protection**: Django CSRF tokens
4. **RBAC**: Role-based access control at database and application level
5. **Audit Logging**: All sensitive operations logged
6. **Session Management**: Secure session handling

---

## 📊 Database Statistics

- **Total Tables**: 12
- **Total Triggers**: 7
- **Total Stored Procedures**: 4
- **Total Functions**: 4
- **Total Views**: 4
- **Total Indexes**: 25+
- **Total Constraints**: 30+

---

## 🎓 Academic Evaluation Points

This project demonstrates:

1. ✅ **Database Design**: BCNF normalization
2. ✅ **Advanced SQL**: Triggers, Stored Procedures, Functions, Cursors
3. ✅ **Data Integrity**: Constraints, Transactions
4. ✅ **Performance**: Indexes, Query Optimization
5. ✅ **Security**: RBAC, Audit Logging, Authentication
6. ✅ **Real-World Application**: Complete e-commerce system
7. ✅ **Code Quality**: Well-commented, production-ready

---

## 📝 Notes for Viva

### Questions You Might Be Asked:

1. **Why BCNF?**
   - Eliminates redundancy, ensures data integrity

2. **When to use triggers vs stored procedures?**
   - Triggers: Automatic actions (audit logs, inventory updates)
   - Procedures: Complex business logic called from application

3. **Explain transaction handling in place_order procedure**
   - Uses BEGIN/COMMIT/ROLLBACK for atomicity
   - Ensures all operations succeed or fail together

4. **How do indexes improve performance?**
   - Create B-tree structures for faster lookups
   - Reduce full table scans

5. **Explain RBAC implementation**
   - Database level: user_roles table with foreign keys
   - Application level: Django decorators check roles

---

## 🤝 Contributing

This is a final year project. For improvements or bug fixes:
1. Fork the repository
2. Create a feature branch
3. Make changes
4. Submit a pull request

---

## 📄 License

This project is created for academic purposes.

---

## 👨‍💻 Author

**Final Year DBMS Project**
- Demonstrating Advanced Database Management System Concepts
- Production-Level E-Commerce Application
- Complete with Authentication, RBAC, and Database Controls

---

## 📞 Support

For questions or issues:
- Check SQL scripts in `sql_scripts/` directory
- Review Django code in `ecommerce/` directory
- Refer to this README for concepts explanation

---

**Thank you for reviewing this project!**

*This project demonstrates comprehensive knowledge of DBMS concepts suitable for final year evaluation and viva voce examination.*










