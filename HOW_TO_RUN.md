# How to Run the E-Commerce DBMS Project

## Quick Start Guide

### Prerequisites
- ✅ Python 3.8+ (You have Python 3.13.5)
- ✅ MySQL Server installed and running
- ✅ Database `ecommerce_dbms` created

---

## Step-by-Step Instructions

### 1. Navigate to Project Directory
```powershell
cd c:\Users\Admin\OneDrive\Desktop\DBMS
```

### 2. Create Virtual Environment (if not already created)
```powershell
python -m venv venv
```

### 3. Activate Virtual Environment
```powershell
.\venv\Scripts\Activate.ps1
```

If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 4. Install Dependencies
```powershell
pip install -r requirements.txt
pip install mysqlclient
```

**Note**: If `mysqlclient` installation fails on Windows, you can use:
```powershell
pip install pymysql
```
Then add this to the top of `ecommerce_project/settings.py`:
```python
import pymysql
pymysql.install_as_MySQLdb()
```

### 5. Database Setup

#### Option A: Using MySQL (Current Configuration)
Make sure MySQL is running and the database exists:
```sql
CREATE DATABASE IF NOT EXISTS ecommerce_dbms;
```

Then run the SQL scripts:
```powershell
# Using MySQL command line (adjust credentials as needed)
mysql -u root -p ecommerce_dbms < sql_scripts/01_schema.sql
mysql -u root -p ecommerce_dbms < sql_scripts/02_sample_data.sql
mysql -u root -p ecommerce_dbms < sql_scripts/03_cursors_examples.sql
```

#### Option B: Using Django Migrations (Simpler)
```powershell
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser (Admin Account)
```powershell
python manage.py createsuperuser
```
Follow the prompts to create an admin account.

### 7. Collect Static Files (if needed)
```powershell
python manage.py collectstatic --noinput
```

### 8. Run the Development Server
```powershell
python manage.py runserver
```

### 9. Access the Application
Open your browser and go to:
- **Home Page**: http://127.0.0.1:8000/
- **Login**: http://127.0.0.1:8000/login/
- **Register**: http://127.0.0.1:8000/register/
- **Admin Panel**: http://127.0.0.1:8000/admin/ (after creating superuser)

---

## Complete Command Sequence (Copy & Paste)

```powershell
# Navigate to project
cd c:\Users\Admin\OneDrive\Desktop\DBMS

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies (if not already installed)
pip install -r requirements.txt
pip install mysqlclient

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional - only first time)
python manage.py createsuperuser

# Run server
python manage.py runserver
```

---

## Troubleshooting

### Issue: MySQL Connection Error
**Solution**: 
1. Make sure MySQL server is running
2. Check database credentials in `ecommerce_project/settings.py`
3. Verify database `ecommerce_dbms` exists

### Issue: mysqlclient Installation Fails
**Solution**: Use PyMySQL instead:
```powershell
pip install pymysql
```
Add to `ecommerce_project/settings.py` (at the top):
```python
import pymysql
pymysql.install_as_MySQLdb()
```

### Issue: Port 8000 Already in Use
**Solution**: Run on a different port:
```powershell
python manage.py runserver 8001
```

### Issue: Static Files Not Loading
**Solution**: 
```powershell
python manage.py collectstatic
```

### Issue: Module Not Found
**Solution**: Make sure virtual environment is activated and dependencies are installed:
```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## Database Configuration

Current settings in `ecommerce_project/settings.py`:
- **Database**: MySQL
- **Name**: `ecommerce_dbms`
- **User**: `root`
- **Password**: `seena`
- **Host**: `localhost`
- **Port**: `3306`

**To change these**, edit `ecommerce_project/settings.py` lines 239-251.

---

## Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

---

## Next Steps After Running

1. ✅ Visit http://127.0.0.1:8000/ to see the home page
2. ✅ Register a new account at http://127.0.0.1:8000/register/
3. ✅ Login at http://127.0.0.1:8000/login/
4. ✅ Access admin panel at http://127.0.0.1:8000/admin/
5. ✅ Explore the new authentication UI design!

---

## Quick Reference

| Command | Purpose |
|---------|---------|
| `python manage.py runserver` | Start development server |
| `python manage.py migrate` | Apply database migrations |
| `python manage.py createsuperuser` | Create admin account |
| `python manage.py collectstatic` | Collect static files |
| `.\venv\Scripts\Activate.ps1` | Activate virtual environment |

---

**Enjoy your E-Commerce DBMS Project! 🚀**

