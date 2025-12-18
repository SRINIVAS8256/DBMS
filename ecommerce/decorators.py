"""
Custom decorators for role-based access control (RBAC)
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.db import connection


def role_required(*allowed_roles):
    """
    Decorator to restrict access based on user roles
    Usage: @role_required('ADMIN', 'SELLER')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Please login to access this page.')
                return redirect('login')
            
            # Check user roles from database
            user_roles = get_user_roles(request.user.id)
            
            # Check if user has any of the allowed roles
            has_role = any(role in allowed_roles for role in user_roles)
            
            if not has_role:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('home')
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def get_user_roles(user_id):
    """Get list of role names for a user"""
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT r.role_name 
            FROM user_roles ur
            JOIN roles r ON ur.role_id = r.id
            WHERE ur.user_id = %s
        """, [user_id])
        return [row[0] for row in cursor.fetchall()]


def has_role(user, role_name):
    """Check if user has a specific role"""
    roles = get_user_roles(user.id)
    return role_name in roles






