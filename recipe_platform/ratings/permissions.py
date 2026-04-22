from rest_framework.permissions import BasePermission


class IsCustomerPermission(BasePermission):
    """
    Allows write access only to users with user_type == 'customer'.
    Sellers can only view ratings, not create them.
    """
    message = 'Only customers can rate recipes.'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        from rest_framework.permissions import SAFE_METHODS
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_customer
