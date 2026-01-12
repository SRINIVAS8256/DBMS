# Quick Start Guide

## ✅ Server is Running!

The Django development server is now running at: **http://127.0.0.1:8000**

## 🚀 Next Steps

### 1. Access the Application
Open your browser and go to: `http://127.0.0.1:8000`

### 2. Create a Superuser (Admin Account)

Open a new terminal/command prompt and run:

```bash
venv\Scripts\Activate.ps1
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 3. Important Notes

#### Database Configuration
Currently using **SQLite** (db.sqlite3) for quick testing.

**Note**: SQLite does NOT support:
- Stored Procedures
- Triggers (limited support)
- Advanced Functions
- Cursors

To use the **full advanced DBMS features**, you need to:
1. Install PostgreSQL or MySQL
2. Install `psycopg2-binary` (for PostgreSQL) or `mysqlclient` (for MySQL)
3. Update `ecommerce_project/settings.py` database configuration
4. Run the SQL scripts from `sql_scripts/` directory to create triggers, procedures, functions, etc.

#### For Full Features (PostgreSQL/MySQL):

1. **Install PostgreSQL**:
   - Download from: https://www.postgresql.org/download/windows/
   - Install and create database: `CREATE DATABASE ecommerce_dbms;`

2. **Install psycopg2** (requires Visual C++ Build Tools on Windows):
   ```bash
   pip install psycopg2-binary
   ```

3. **Update settings.py**:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.postgresql',
           'NAME': 'ecommerce_dbms',
           'USER': 'postgres',
           'PASSWORD': 'your_password',
           'HOST': 'localhost',
           'PORT': '5432',
       }
   }
   ```

4. **Run SQL Scripts**:
   ```bash
   psql -U postgres -d ecommerce_dbms -f sql_scripts/01_schema.sql
   psql -U postgres -d ecommerce_dbms -f sql_scripts/02_sample_data.sql
   psql -U postgres -d ecommerce_dbms -f sql_scripts/03_cursors_examples.sql
   ```

### 4. Current Features Available (with SQLite)

✅ User registration and login
✅ Product browsing
✅ Shopping cart
✅ Order management (basic)
✅ Admin interface
✅ Seller interface

❌ Advanced SQL features (triggers, stored procedures, functions, cursors) - require PostgreSQL/MySQL

### 5. URLs to Try

- Home: http://127.0.0.1:8000/
- Register: http://127.0.0.1:8000/register/
- Login: http://127.0.0.1:8000/login/
- Admin: http://127.0.0.1:8000/admin/ (after creating superuser)

### 6. Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

To start again:
```bash
venv\Scripts\Activate.ps1
python manage.py runserver
```

---

## 📝 Project Status

✅ Virtual environment created
✅ Dependencies installed (Django, Pillow, python-decouple)
✅ Migrations created and applied
✅ Server running on port 8000
✅ Database: SQLite (for quick testing)
⚠️ Advanced DBMS features require PostgreSQL/MySQL

---

Enjoy exploring the E-Commerce Management System! 🎉










