from rest_framework.permissions import BasePermission


class IsSellerPermission(BasePermission):
    """
    Allows write access only to users with user_type == 'seller'.
    Read access is granted to all authenticated users.
    """
    message = 'Only sellers can perform this action.'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        # Safe methods (GET, HEAD, OPTIONS) are allowed for all authenticated users
        from rest_framework.permissions import SAFE_METHODS
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_seller

    def has_object_permission(self, request, view, obj):
        from rest_framework.permissions import SAFE_METHODS
        if request.method in SAFE_METHODS:
            return True
        # Only the seller who owns the recipe can edit/delete it
        return obj.seller == request.user
