"""
Database utility functions for raw SQL operations
This module handles calls to stored procedures, functions, and raw SQL queries
"""

from django.db import connection, transaction
from django.db.utils import IntegrityError
import json


def execute_stored_procedure(procedure_name, params=None):
    """
    Execute a stored procedure with given parameters
    Returns: cursor.fetchall() result
    """
    with connection.cursor() as cursor:
        if params:
            placeholders = ','.join(['%s'] * len(params))
            cursor.callproc(procedure_name, params)
        else:
            cursor.callproc(procedure_name)
        return cursor.fetchall()


def execute_function(function_name, params=None):
    """
    Execute a database function
    Returns: function result
    """
    with connection.cursor() as cursor:
        if params:
            placeholders = ','.join(['%s'] * len(params))
            query = f"SELECT {function_name}({placeholders})"
            cursor.execute(query, params)
        else:
            query = f"SELECT {function_name}()"
            cursor.execute(query)
        result = cursor.fetchone()
        return result[0] if result else None


def place_order(user_id, cart_items, shipping_address):
    """
    Call stored procedure to place an order
    cart_items: list of dicts with 'product_id' and 'quantity'
    """
    try:
        with transaction.atomic():
            cart_json = json.dumps(cart_items)
            with connection.cursor() as cursor:
                cursor.callproc('place_order', [user_id, cart_json, shipping_address])
                # Get the result if procedure returns anything
                return True
    except Exception as e:
        raise Exception(f"Error placing order: {str(e)}")


def process_payment(order_id, payment_amount, payment_method):
    """
    Call stored procedure to process payment
    """
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.callproc('process_payment', [order_id, payment_amount, payment_method])
                return True
    except Exception as e:
        raise Exception(f"Error processing payment: {str(e)}")


def cancel_order(order_id):
    """
    Call stored procedure to cancel an order
    """
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.callproc('cancel_order', [order_id])
                return True
    except Exception as e:
        raise Exception(f"Error cancelling order: {str(e)}")


def calculate_order_total(order_id):
    """Calculate order total using database function"""
    return execute_function('calculate_order_total', [order_id])


def check_product_availability(product_id, quantity):
    """Check if product is available using database function"""
    return execute_function('check_product_availability', [product_id, quantity])


def determine_loyalty_level(user_id):
    """Get customer loyalty level using database function"""
    return execute_function('determine_customer_loyalty_level', [user_id])


def get_daily_sales_report(report_date):
    """Get daily sales report using cursor function"""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM generate_daily_sales_report(%s)",
            [report_date]
        )
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_monthly_revenue_per_product(year, month):
    """Get monthly revenue per product using cursor function"""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT * FROM calculate_monthly_revenue_per_product(%s, %s)",
            [year, month]
        )
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def log_user_login(user_id, ip_address, user_agent):
    """
    Log user login event to audit_logs table
    This simulates the login trigger functionality
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO audit_logs (user_id, action, table_name, record_id)
                VALUES (%s, 'LOGIN', 'users', %s)
            """, [user_id, user_id])
    except:
        pass  # Ignore if audit log fails






