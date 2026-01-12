"""
Context processors for template context
"""

from django.db import connection


def cart_count(request):
    """Add cart item count to template context"""
    if request.user.is_authenticated:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM cart WHERE user_id = %s",
                    [request.user.id]
                )
                count = cursor.fetchone()[0]
            return {'cart_count': count}
        except Exception:
            return {'cart_count': 0}
    return {'cart_count': 0}











