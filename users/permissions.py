from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """Check if user has admin role"""
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.has_role('admin')
        )


class IsNormalUser(permissions.BasePermission):
    """Check if user has normal role"""
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.has_role('normal')
        )


class CanBorrowBooks(permissions.BasePermission):
    """Check if user can borrow books (normal or admin)"""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.has_role('normal') or request.user.has_role('admin')


class CanSearchBooks(permissions.BasePermission):
    """Check if user can search books (all authenticated users and guests)"""
    def has_permission(self, request, view):
        # Allow all authenticated users and guests (no authentication required for search)
        return True

