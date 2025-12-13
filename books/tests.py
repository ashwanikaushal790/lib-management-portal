from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from .models import Book, Loan
from users.models import Role, Permission

User = get_user_model()


class BookModelTest(TestCase):
    """Test cases for Book model"""
    
    def setUp(self):
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='1234567890123',
            quantity=5,
            price=29.99,
            description='A test book',
            page_count=300,
            status='available'
        )
    
    def test_book_creation(self):
        """Test creating a book"""
        self.assertEqual(self.book.title, 'Test Book')
        self.assertEqual(self.book.author, 'Test Author')
        self.assertEqual(self.book.isbn, '1234567890123')
        self.assertEqual(self.book.quantity, 5)
        self.assertEqual(float(self.book.price), 29.99)
        self.assertEqual(self.book.status, 'available')
        self.assertTrue(self.book.id)
    
    def test_book_str(self):
        """Test book string representation"""
        self.assertEqual(str(self.book), 'Test Book by Test Author')
    
    def test_book_isbn_unique(self):
        """Test that ISBN must be unique"""
        with self.assertRaises(Exception):
            Book.objects.create(
                title='Another Book',
                author='Another Author',
                isbn='1234567890123',
                quantity=3,
                price=19.99
            )
    
    def test_book_update_availability_available(self):
        """Test update_availability when book is available"""
        self.book.quantity = 5
        self.book.status = 'unavailable'
        self.book.save()
        
        # No active loans
        self.book.update_availability()
        self.assertEqual(self.book.status, 'available')
    
    def test_book_update_availability_unavailable(self):
        """Test update_availability when book is unavailable"""
        # Create a user and loan
        permission = Permission.objects.create(
            name='Borrow Books',
            codename='borrow_books',
            description='Permission to borrow books'
        )
        role = Role.objects.create(
            name='normal',
            permission=permission,
            description='Normal user role'
        )
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            role=role
        )
        
        self.book.quantity = 1
        self.book.save()
        
        # Create active loan
        Loan.objects.create(
            user=user,
            book=self.book,
            status='borrowed'
        )
        
        self.book.update_availability()
        self.assertEqual(self.book.status, 'unavailable')
    
    def test_book_default_status(self):
        """Test book default status"""
        new_book = Book.objects.create(
            title='New Book',
            author='New Author',
            isbn='9876543210987',
            quantity=10,
            price=39.99
        )
        self.assertEqual(new_book.status, 'available')


class LoanModelTest(TestCase):
    """Test cases for Loan model"""
    
    def setUp(self):
        # Create permission and role
        self.permission = Permission.objects.create(
            name='Borrow Books',
            codename='borrow_books',
            description='Permission to borrow books'
        )
        self.role = Role.objects.create(
            name='normal',
            permission=self.permission,
            description='Normal user role'
        )
        
        # Create user
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            role=self.role
        )
        
        # Create book
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='1234567890123',
            quantity=5,
            price=29.99
        )
        
        # Create loan
        self.loan = Loan.objects.create(
            user=self.user,
            book=self.book,
            status='borrowed'
        )
    
    def test_loan_creation(self):
        """Test creating a loan"""
        self.assertEqual(self.loan.user, self.user)
        self.assertEqual(self.loan.book, self.book)
        self.assertEqual(self.loan.status, 'borrowed')
        self.assertIsNone(self.loan.return_date)
        self.assertTrue(self.loan.id)
    
    def test_loan_str(self):
        """Test loan string representation"""
        expected = f'{self.user.email} - {self.book.title} (borrowed)'
        self.assertEqual(str(self.loan), expected)
    
    def test_loan_return_book(self):
        """Test return_book method"""
        self.assertEqual(self.loan.status, 'borrowed')
        self.assertIsNone(self.loan.return_date)
        
        self.loan.return_book()
        
        self.loan.refresh_from_db()
        self.assertEqual(self.loan.status, 'returned')
        self.assertIsNotNone(self.loan.return_date)
    
    def test_loan_return_book_updates_availability(self):
        """Test that returning a book updates book availability"""
        self.book.quantity = 1
        self.book.status = 'unavailable'
        self.book.save()
        
        self.loan.return_book()
        
        self.book.refresh_from_db()
        self.assertEqual(self.book.status, 'available')
    
    def test_loan_default_status(self):
        """Test loan default status"""
        new_loan = Loan.objects.create(
            user=self.user,
            book=self.book
        )
        self.assertEqual(new_loan.status, 'borrowed')


class BookSerializerTest(TestCase):
    """Test cases for Book serializers"""
    
    def setUp(self):
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='1234567890123',
            quantity=5,
            price=29.99,
            description='A test book',
            page_count=300
        )
    
    def test_book_serializer_read(self):
        """Test BookSerializer read operations"""
        from .serializers import BookSerializer
        
        serializer = BookSerializer(self.book)
        self.assertEqual(serializer.data['title'], 'Test Book')
        self.assertEqual(serializer.data['author'], 'Test Author')
        self.assertEqual(serializer.data['isbn'], '1234567890123')
        self.assertIn('id', serializer.data)
        self.assertIn('created_at', serializer.data)
    
    def test_book_serializer_create(self):
        """Test BookSerializer create operations"""
        from .serializers import BookSerializer
        
        data = {
            'title': 'New Book',
            'author': 'New Author',
            'isbn': '9876543210987',
            'quantity': 10,
            'price': '39.99',
            'description': 'A new book',
            'page_count': 400
        }
        serializer = BookSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        book = serializer.save()
        self.assertEqual(book.title, 'New Book')
        self.assertEqual(book.isbn, '9876543210987')
    
    def test_borrow_book_serializer(self):
        """Test BorrowBookSerializer"""
        from .serializers import BorrowBookSerializer
        
        data = {'book_id': self.book.id}
        serializer = BorrowBookSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['book_id'], self.book.id)
    
    def test_return_book_serializer(self):
        """Test ReturnBookSerializer"""
        from .serializers import ReturnBookSerializer
        
        permission = Permission.objects.create(
            name='Borrow Books',
            codename='borrow_books',
            description='Permission to borrow books'
        )
        role = Role.objects.create(
            name='normal',
            permission=permission,
            description='Normal user role'
        )
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            role=role
        )
        
        loan = Loan.objects.create(
            user=user,
            book=self.book,
            status='borrowed'
        )
        
        data = {'loan_id': loan.id}
        serializer = ReturnBookSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['loan_id'], loan.id)


class BookViewTest(APITestCase):
    """Test cases for Book views"""
    
    def setUp(self):
        self.client = APIClient()
        
        # Create permissions and roles
        self.search_permission = Permission.objects.create(
            name='Search Books',
            codename='search_books',
            description='Permission to search books'
        )
        self.borrow_permission = Permission.objects.create(
            name='Borrow Books',
            codename='borrow_books',
            description='Permission to borrow books'
        )
        self.manage_books_permission = Permission.objects.create(
            name='Manage Books',
            codename='manage_books',
            description='Permission to manage books'
        )
        self.manage_users_permission = Permission.objects.create(
            name='Manage Users',
            codename='manage_users',
            description='Permission to manage users'
        )
        
        self.normal_role = Role.objects.create(
            name='normal',
            permission=self.borrow_permission,
            description='Normal user role'
        )
        self.admin_role = Role.objects.create(
            name='admin',
            permission=self.manage_books_permission,
            description='Admin user role'
        )
        
        # Create users
        self.normal_user = User.objects.create_user(
            email='normal@example.com',
            password='normalpass123',
            first_name='Normal',
            last_name='User',
            role=self.normal_role
        )
        self.admin_user = User.objects.create_user(
            email='admin@example.com',
            password='adminpass123',
            first_name='Admin',
            last_name='User',
            role=self.admin_role
        )
        
        # Create books
        self.book1 = Book.objects.create(
            title='Python Programming',
            author='John Doe',
            isbn='1234567890123',
            quantity=5,
            price=29.99,
            description='Learn Python',
            status='available'
        )
        self.book2 = Book.objects.create(
            title='Django Web Development',
            author='Jane Smith',
            isbn='9876543210987',
            quantity=3,
            price=39.99,
            description='Learn Django',
            status='available'
        )
    
    def test_book_list_view_public_access(self):
        """Test book list view is accessible to all"""
        url = '/api/books/books/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Handle pagination
        if 'results' in response.data:
            self.assertIsInstance(response.data['results'], list)
        else:
            self.assertIsInstance(response.data, list)
    
    def test_book_list_view_with_filters(self):
        """Test book list view with filters"""
        url = '/api/books/books/?status=available&author=John'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Handle pagination
        data = response.data['results'] if 'results' in response.data else response.data
        self.assertGreaterEqual(len(data), 1)
    
    def test_book_detail_view(self):
        """Test book detail view"""
        url = f'/api/books/books/{self.book1.id}/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Python Programming')
    
    def test_book_search_view(self):
        """Test book search endpoint"""
        url = '/api/books/books/search/?q=Python'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertIn('Python', response.data[0]['title'])
    
    def test_book_search_view_no_query(self):
        """Test book search without query parameter"""
        url = '/api/books/books/search/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_book_create_view_admin_only(self):
        """Test book create view (admin only)"""
        url = '/api/books/books/'
        data = {
            'title': 'New Book',
            'author': 'New Author',
            'isbn': '1111111111111',
            'quantity': 10,
            'price': '49.99',
            'description': 'A new book'
        }
        
        # Normal user should be forbidden
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Admin user should succeed
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'New Book')
    
    def test_book_update_view_admin_only(self):
        """Test book update view (admin only)"""
        url = f'/api/books/books/{self.book1.id}/'
        data = {'title': 'Updated Title'}
        
        # Normal user should be forbidden
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Admin user should succeed
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Updated Title')
    
    def test_book_delete_view_admin_only(self):
        """Test book delete view (admin only)"""
        book_to_delete = Book.objects.create(
            title='To Delete',
            author='Author',
            isbn='2222222222222',
            quantity=1,
            price=19.99
        )
        url = f'/api/books/books/{book_to_delete.id}/'
        
        # Normal user should be forbidden
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Admin user should succeed
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Book.objects.filter(id=book_to_delete.id).exists())


class LoanViewTest(APITestCase):
    """Test cases for Loan views"""
    
    def setUp(self):
        self.client = APIClient()
        
        # Create permissions and roles
        self.search_permission = Permission.objects.create(
            name='Search Books',
            codename='search_books',
            description='Permission to search books'
        )
        self.borrow_permission = Permission.objects.create(
            name='Borrow Books',
            codename='borrow_books',
            description='Permission to borrow books'
        )
        self.manage_books_permission = Permission.objects.create(
            name='Manage Books',
            codename='manage_books',
            description='Permission to manage books'
        )
        self.manage_users_permission = Permission.objects.create(
            name='Manage Users',
            codename='manage_users',
            description='Permission to manage users'
        )
        
        self.normal_role = Role.objects.create(
            name='normal',
            permission=self.borrow_permission,
            description='Normal user role'
        )
        self.admin_role = Role.objects.create(
            name='admin',
            permission=self.manage_users_permission,
            description='Admin user role'
        )
        
        # Create users
        self.normal_user = User.objects.create_user(
            email='normal@example.com',
            password='normalpass123',
            first_name='Normal',
            last_name='User',
            role=self.normal_role
        )
        self.admin_user = User.objects.create_user(
            email='admin@example.com',
            password='adminpass123',
            first_name='Admin',
            last_name='User',
            role=self.admin_role
        )
        
        # Create books
        self.book1 = Book.objects.create(
            title='Python Programming',
            author='John Doe',
            isbn='1234567890123',
            quantity=5,
            price=29.99,
            status='available'
        )
        self.book2 = Book.objects.create(
            title='Django Web Development',
            author='Jane Smith',
            isbn='9876543210987',
            quantity=0,
            price=39.99,
            status='unavailable'
        )
    
    def test_borrow_book_view(self):
        """Test borrow book endpoint"""
        url = '/api/books/loans/borrow/'
        self.client.force_authenticate(user=self.normal_user)
        data = {'book_id': self.book1.id}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['book']['id'], self.book1.id)
        self.assertEqual(response.data['status'], 'borrowed')
    
    def test_borrow_book_view_unavailable(self):
        """Test borrowing unavailable book"""
        url = '/api/books/loans/borrow/'
        self.client.force_authenticate(user=self.normal_user)
        data = {'book_id': self.book2.id}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    def test_borrow_book_view_duplicate(self):
        """Test borrowing same book twice"""
        url = '/api/books/loans/borrow/'
        self.client.force_authenticate(user=self.normal_user)
        data = {'book_id': self.book1.id}
        
        # First borrow
        response1 = self.client.post(url, data, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        
        # Second borrow (should fail)
        response2 = self.client.post(url, data, format='json')
        self.assertEqual(response2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response2.data)
    
    def test_return_book_view(self):
        """Test return book endpoint"""
        # First borrow a book
        loan = Loan.objects.create(
            user=self.normal_user,
            book=self.book1,
            status='borrowed'
        )
        
        url = '/api/books/loans/return_book/'
        self.client.force_authenticate(user=self.normal_user)
        data = {'loan_id': loan.id}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'returned')
        self.assertIsNotNone(response.data['return_date'])
    
    def test_return_book_view_already_returned(self):
        """Test returning already returned book"""
        loan = Loan.objects.create(
            user=self.normal_user,
            book=self.book1,
            status='returned',
            return_date=timezone.now()
        )
        
        url = '/api/books/loans/return_book/'
        self.client.force_authenticate(user=self.normal_user)
        data = {'loan_id': loan.id}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
    
    def test_return_book_view_unauthorized(self):
        """Test returning book by different user"""
        other_user = User.objects.create_user(
            email='other@example.com',
            password='otherpass123',
            first_name='Other',
            last_name='User',
            role=self.normal_role
        )
        
        loan = Loan.objects.create(
            user=other_user,
            book=self.book1,
            status='borrowed'
        )
        
        url = '/api/books/loans/return_book/'
        self.client.force_authenticate(user=self.normal_user)
        data = {'loan_id': loan.id}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_my_loans_view(self):
        """Test my loans endpoint"""
        # Create loans for normal user
        Loan.objects.create(
            user=self.normal_user,
            book=self.book1,
            status='borrowed'
        )
        
        url = '/api/books/loans/my_loans/'
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_loan_list_view_user_sees_only_own(self):
        """Test loan list view - users see only their loans"""
        # Create loans for both users
        Loan.objects.create(
            user=self.normal_user,
            book=self.book1,
            status='borrowed'
        )
        Loan.objects.create(
            user=self.admin_user,
            book=self.book1,
            status='borrowed'
        )
        
        url = '/api/books/loans/'
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Handle pagination
        data = response.data['results'] if 'results' in response.data else response.data
        # Should only see own loans
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['user']['email'], 'normal@example.com')
    
    def test_loan_list_view_admin_sees_all(self):
        """Test loan list view - admin sees all loans"""
        # Create loans for both users
        Loan.objects.create(
            user=self.normal_user,
            book=self.book1,
            status='borrowed'
        )
        Loan.objects.create(
            user=self.admin_user,
            book=self.book1,
            status='borrowed'
        )
        
        url = '/api/books/loans/'
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Handle pagination
        data = response.data['results'] if 'results' in response.data else response.data
        # Admin should see all loans
        self.assertGreaterEqual(len(data), 2)
