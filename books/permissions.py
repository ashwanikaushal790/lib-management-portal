from rest_framework import permissions
from users.permissions import IsAdminUser, CanBorrowBooks, CanSearchBooks


class BookPermission(permissions.BasePermission):
    """Permission class for book operations"""
    def has_permission(self, request, view):
        if view.action in ['list', 'retrieve', 'search']:
            # Anyone can search/view books
            return CanSearchBooks().has_permission(request, view)
        elif view.action in ['create', 'update', 'partial_update', 'destroy']:
            # Only admin can create/update/delete books
            return IsAdminUser().has_permission(request, view)
        return False


class LoanPermission(permissions.BasePermission):
    """Permission class for loan operations"""
    def has_permission(self, request, view):
        if view.action in ['create', 'borrow']:
            # Normal users and admin can borrow
            return CanBorrowBooks().has_permission(request, view)
        elif view.action in ['list', 'retrieve', 'return_book', 'my_loans']:
            # Authenticated users can view their loans
            return permissions.IsAuthenticated().has_permission(request, view)
        elif view.action in ['update', 'partial_update', 'destroy']:
            # Only admin can modify loans
            return IsAdminUser().has_permission(request, view)
        return False

