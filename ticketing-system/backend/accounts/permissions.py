from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'Admin'


class IsSupportOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ('Support', 'Admin')


class IsUserRole(permissions.BasePermission):
    """Only regular User role (for ticket creation)."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'User'
