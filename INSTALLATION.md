# Installation Guide

## Quick Start

### 1. Prerequisites
- Python 3.8+
- PostgreSQL 12+ (or MySQL 8.0+)
- pip

### 2. Database Setup

#### PostgreSQL:
```bash
# Create database
createdb ecommerce_dbms

# Run schema
psql -U postgres -d ecommerce_dbms -f sql_scripts/01_schema.sql

# Insert sample data
psql -U postgres -d ecommerce_dbms -f sql_scripts/02_sample_data.sql

# Add cursors
psql -U postgres -d ecommerce_dbms -f sql_scripts/03_cursors_examples.sql
```

#### MySQL:
```bash
# Create database
mysql -u root -p -e "CREATE DATABASE ecommerce_dbms;"

# Run scripts (adjust syntax for MySQL)
mysql -u root -p ecommerce_dbms < sql_scripts/01_schema.sql
mysql -u root -p ecommerce_dbms < sql_scripts/02_sample_data.sql
mysql -u root -p ecommerce_dbms < sql_scripts/03_cursors_examples.sql
```

### 3. Python Setup

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Django Configuration

Edit `ecommerce_project/settings.py` with your database credentials.

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser

```bash
python manage.py createsuperuser
```

### 7. Run Server

```bash
python manage.py runserver
```

Access at: http://127.0.0.1:8000

## Default Users (from sample data)

- **Admin**: username: `admin`, password: `admin123` (change after first login!)
- **Customer**: username: `john_doe`, password: `customer123`
- **Seller**: username: `jane_smith`, password: `seller123`

**Note**: Passwords in sample data are examples. In production, all passwords should be properly hashed using Django's password system.










