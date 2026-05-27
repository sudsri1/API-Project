from rest_framework import permissions


class IsManager(permissions.BasePermission):
    """
    Allows access only to users in the manager group.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.groups.filter(name='manager').exists()


class IsDeliveryStaff(permissions.BasePermission):
    """
    Allows access only to users in the delivery crew group.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.groups.filter(name='delivery').exists()


class IsCustomer(permissions.BasePermission):
    """
    Allows access only to authenticated users who are not in manager or delivery groups.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and not (
            request.user.groups.filter(name='manager').exists() or 
            request.user.groups.filter(name='delivery').exists()
        )
