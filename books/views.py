from rest_framework import status, generics, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.db.models import Q
from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import Book, Loan
from .serializers import (
    BookSerializer, LoanSerializer, BorrowBookSerializer, ReturnBookSerializer
)
from .permissions import BookPermission, LoanPermission
from users.permissions import IsAdminUser, CanBorrowBooks


class BookViewSet(viewsets.ModelViewSet):
    """ViewSet for Book CRUD operations"""
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [BookPermission]

    def get_queryset(self):
        queryset = Book.objects.all()
        # Allow filtering by status, author, title
        status_filter = self.request.query_params.get('status', None)
        author_filter = self.request.query_params.get('author', None)
        title_filter = self.request.query_params.get('title', None)
        
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if author_filter:
            queryset = queryset.filter(author__icontains=author_filter)
        if title_filter:
            queryset = queryset.filter(title__icontains=title_filter)
        
        return queryset

    @swagger_auto_schema(
        operation_description="List all books (Search functionality - available to all)",
        manual_parameters=[
            openapi.Parameter('status', openapi.IN_QUERY, description="Filter by status (available/unavailable)", type=openapi.TYPE_STRING),
            openapi.Parameter('author', openapi.IN_QUERY, description="Filter by author name", type=openapi.TYPE_STRING),
            openapi.Parameter('title', openapi.IN_QUERY, description="Filter by title", type=openapi.TYPE_STRING),
        ],
        responses={200: BookSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Get book details",
        responses={200: BookSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Create a new book (Admin only)",
        request_body=BookSerializer,
        responses={201: BookSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Update a book (Admin only)",
        request_body=BookSerializer,
        responses={200: BookSerializer}
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partially update a book (Admin only)",
        request_body=BookSerializer,
        responses={200: BookSerializer}
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Delete a book (Admin only)",
        responses={204: 'Book deleted successfully'}
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Search books by title, author, or ISBN (Available to all)",
        manual_parameters=[
            openapi.Parameter('q', openapi.IN_QUERY, description="Search query", type=openapi.TYPE_STRING, required=True),
        ],
        responses={200: BookSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def search(self, request):
        """Search books by title, author, or ISBN"""
        query = request.query_params.get('q', '')
        if not query:
            return Response(
                {'error': 'Search query parameter "q" is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        books = Book.objects.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(isbn__icontains=query)
        )
        serializer = self.get_serializer(books, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class LoanViewSet(viewsets.ModelViewSet):
    """ViewSet for Loan operations"""
    queryset = Loan.objects.all()
    serializer_class = LoanSerializer
    permission_classes = [LoanPermission]

    def get_queryset(self):
        queryset = Loan.objects.all()
        # Non-admin users can only see their own loans
        if not self.request.user.has_role('admin'):
            queryset = queryset.filter(user=self.request.user)
        return queryset

    @swagger_auto_schema(
        operation_description="List all loans (Admin sees all, users see only their loans)",
        responses={200: LoanSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Get loan details",
        responses={200: LoanSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Borrow a book (Normal users and Admin)",
        request_body=BorrowBookSerializer,
        responses={
            201: LoanSerializer,
            400: 'Bad Request'
        }
    )
    @action(detail=False, methods=['post'], permission_classes=[CanBorrowBooks])
    def borrow(self, request):
        """Borrow a book"""
        serializer = BorrowBookSerializer(data=request.data)
        if serializer.is_valid():
            book_id = serializer.validated_data['book_id']
            try:
                book = Book.objects.get(id=book_id)
                
                # Check if book is available
                if book.status != 'available':
                    return Response(
                        {'error': 'Book is not available'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Check if user already has this book borrowed
                active_loan = Loan.objects.filter(
                    user=request.user,
                    book=book,
                    status='borrowed'
                ).first()
                
                if active_loan:
                    return Response(
                        {'error': 'You already have this book borrowed'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Create loan
                loan = Loan.objects.create(
                    user=request.user,
                    book=book,
                    status='borrowed'
                )
                
                # Update book availability
                book.update_availability()
                
                return Response(
                    LoanSerializer(loan).data,
                    status=status.HTTP_201_CREATED
                )
            except Book.DoesNotExist:
                return Response(
                    {'error': 'Book not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_description="Return a borrowed book",
        request_body=ReturnBookSerializer,
        responses={
            200: LoanSerializer,
            400: 'Bad Request'
        }
    )
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def return_book(self, request):
        """Return a borrowed book"""
        serializer = ReturnBookSerializer(data=request.data)
        if serializer.is_valid():
            loan_id = serializer.validated_data['loan_id']
            try:
                loan = Loan.objects.get(id=loan_id)
                
                # Check if user owns this loan (unless admin)
                if not request.user.has_role('admin') and loan.user != request.user:
                    return Response(
                        {'error': 'You do not have permission to return this book'},
                        status=status.HTTP_403_FORBIDDEN
                    )
                
                # Check if already returned
                if loan.status == 'returned':
                    return Response(
                        {'error': 'This book has already been returned'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Return the book
                loan.return_book()
                
                return Response(
                    LoanSerializer(loan).data,
                    status=status.HTTP_200_OK
                )
            except Loan.DoesNotExist:
                return Response(
                    {'error': 'Loan not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_description="Get current user's loans",
        responses={200: LoanSerializer(many=True)}
    )
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_loans(self, request):
        """Get current user's loans"""
        loans = Loan.objects.filter(user=request.user).order_by('-created_at')
        serializer = self.get_serializer(loans, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_description="Update a loan (Admin only)",
        request_body=LoanSerializer,
        responses={200: LoanSerializer}
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Partially update a loan (Admin only)",
        request_body=LoanSerializer,
        responses={200: LoanSerializer}
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Delete a loan (Admin only)",
        responses={204: 'Loan deleted successfully'}
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

