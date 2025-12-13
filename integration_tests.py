"""
Integration tests for Library Management System API
Tests complete workflows and end-to-end scenarios
"""
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from users.models import Role, Permission
from books.models import Book, Loan

User = get_user_model()


class UserWorkflowIntegrationTest(APITestCase):
    """Integration tests for user workflows"""
    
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
    
    def test_complete_user_registration_and_login_workflow(self):
        """Test complete user registration and login workflow"""
        # Step 1: Signup
        signup_url = '/api/users/signup/'
        signup_data = {
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'newpass123',
            'password2': 'newpass123'
        }
        signup_response = self.client.post(signup_url, signup_data, format='json')
        self.assertEqual(signup_response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', signup_response.data)
        self.assertIn('refresh', signup_response.data)
        
        access_token = signup_response.data['access']
        user_id = signup_response.data['user']['id']
        
        # Step 2: Use access token to get profile
        profile_url = '/api/users/profile/'
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        profile_response = self.client.get(profile_url)
        self.assertEqual(profile_response.status_code, status.HTTP_200_OK)
        self.assertEqual(profile_response.data['email'], 'newuser@example.com')
        
        # Step 3: Logout
        logout_url = '/api/users/logout/'
        logout_data = {'refresh': signup_response.data['refresh']}
        logout_response = self.client.post(logout_url, logout_data, format='json')
        self.assertEqual(logout_response.status_code, status.HTTP_200_OK)
        
        # Step 4: Login again
        login_url = '/api/users/login/'
        login_data = {
            'email': 'newuser@example.com',
            'password': 'newpass123'
        }
        login_response = self.client.post(login_url, login_data, format='json')
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn('access', login_response.data)
    
    def test_user_profile_update_workflow(self):
        """Test user profile update workflow"""
        # Create and login user
        user = User.objects.create_user(
            email='profile@example.com',
            password='profilepass123',
            first_name='Profile',
            last_name='User',
            role=self.normal_role
        )
        
        login_url = '/api/users/login/'
        login_data = {
            'email': 'profile@example.com',
            'password': 'profilepass123'
        }
        login_response = self.client.post(login_url, login_data, format='json')
        access_token = login_response.data['access']
        
        # Update profile
        profile_url = '/api/users/profile/'
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        update_data = {
            'first_name': 'Updated',
            'last_name': 'Name'
        }
        update_response = self.client.patch(profile_url, update_data, format='json')
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data['first_name'], 'Updated')
        
        # Verify update persisted
        get_response = self.client.get(profile_url)
        self.assertEqual(get_response.data['first_name'], 'Updated')


class BookWorkflowIntegrationTest(APITestCase):
    """Integration tests for book workflows"""
    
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
            status='available'
        )
        self.book2 = Book.objects.create(
            title='Django Web Development',
            author='Jane Smith',
            isbn='9876543210987',
            quantity=3,
            price=39.99,
            status='available'
        )
    
    def test_complete_book_search_workflow(self):
        """Test complete book search workflow (no authentication required)"""
        # Search without authentication
        search_url = '/api/books/books/search/?q=Python'
        response = self.client.get(search_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)
        
        # Get book details
        book_url = f'/api/books/books/{self.book1.id}/'
        detail_response = self.client.get(book_url)
        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_response.data['title'], 'Python Programming')
    
    def test_complete_book_borrow_and_return_workflow(self):
        """Test complete book borrow and return workflow"""
        # Login as normal user
        login_url = '/api/users/login/'
        login_data = {
            'email': 'normal@example.com',
            'password': 'normalpass123'
        }
        login_response = self.client.post(login_url, login_data, format='json')
        access_token = login_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Step 1: Search for books
        search_url = '/api/books/books/search/?q=Python'
        search_response = self.client.get(search_url)
        self.assertEqual(search_response.status_code, status.HTTP_200_OK)
        
        # Step 2: Borrow a book
        borrow_url = '/api/books/loans/borrow/'
        borrow_data = {'book_id': self.book1.id}
        borrow_response = self.client.post(borrow_url, borrow_data, format='json')
        self.assertEqual(borrow_response.status_code, status.HTTP_201_CREATED)
        loan_id = borrow_response.data['id']
        
        # Step 3: Check my loans
        my_loans_url = '/api/books/loans/my_loans/'
        my_loans_response = self.client.get(my_loans_url)
        self.assertEqual(my_loans_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(my_loans_response.data), 1)
        self.assertEqual(my_loans_response.data[0]['status'], 'borrowed')
        
        # Step 4: Return the book
        return_url = '/api/books/loans/return_book/'
        return_data = {'loan_id': loan_id}
        return_response = self.client.post(return_url, return_data, format='json')
        self.assertEqual(return_response.status_code, status.HTTP_200_OK)
        self.assertEqual(return_response.data['status'], 'returned')
        
        # Step 5: Verify book availability updated
        book_url = f'/api/books/books/{self.book1.id}/'
        book_response = self.client.get(book_url)
        self.assertEqual(book_response.status_code, status.HTTP_200_OK)
        # Book should still be available (quantity > 0)
        self.assertEqual(book_response.data['status'], 'available')
    
    def test_admin_book_management_workflow(self):
        """Test admin book management workflow"""
        # Login as admin
        login_url = '/api/users/login/'
        login_data = {
            'email': 'admin@example.com',
            'password': 'adminpass123'
        }
        login_response = self.client.post(login_url, login_data, format='json')
        access_token = login_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Step 1: Create a new book
        create_url = '/api/books/books/'
        create_data = {
            'title': 'New Admin Book',
            'author': 'Admin Author',
            'isbn': '1111111111111',
            'quantity': 10,
            'price': '49.99',
            'description': 'A book created by admin'
        }
        create_response = self.client.post(create_url, create_data, format='json')
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        book_id = create_response.data['id']
        
        # Step 2: Update the book
        update_url = f'/api/books/books/{book_id}/'
        update_data = {'title': 'Updated Admin Book'}
        update_response = self.client.patch(update_url, update_data, format='json')
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data['title'], 'Updated Admin Book')
        
        # Step 3: List all books
        list_url = '/api/books/books/'
        list_response = self.client.get(list_url)
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        # Handle pagination
        data = list_response.data['results'] if 'results' in list_response.data else list_response.data
        self.assertGreaterEqual(len(data), 3)  # At least 3 books
        
        # Step 4: Delete the book
        delete_response = self.client.delete(update_url)
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        
        # Verify book is deleted
        get_response = self.client.get(update_url)
        self.assertEqual(get_response.status_code, status.HTTP_404_NOT_FOUND)


class CompleteSystemIntegrationTest(APITestCase):
    """Complete system integration tests"""
    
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
        
        # Create admin user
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
    
    def test_complete_library_management_workflow(self):
        """Test complete library management workflow from signup to borrowing"""
        # Step 1: Guest searches for books (no auth)
        search_url = '/api/books/books/search/?q=Python'
        search_response = self.client.get(search_url)
        self.assertEqual(search_response.status_code, status.HTTP_200_OK)
        
        # Step 2: Guest signs up
        signup_url = '/api/users/signup/'
        signup_data = {
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'newpass123',
            'password2': 'newpass123'
        }
        signup_response = self.client.post(signup_url, signup_data, format='json')
        self.assertEqual(signup_response.status_code, status.HTTP_201_CREATED)
        access_token = signup_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')
        
        # Step 3: New user searches for books (authenticated)
        search_response = self.client.get(search_url)
        self.assertEqual(search_response.status_code, status.HTTP_200_OK)
        
        # Step 4: New user borrows a book
        borrow_url = '/api/books/loans/borrow/'
        borrow_data = {'book_id': self.book1.id}
        borrow_response = self.client.post(borrow_url, borrow_data, format='json')
        self.assertEqual(borrow_response.status_code, status.HTTP_201_CREATED)
        loan_id = borrow_response.data['id']
        
        # Step 5: Check book availability decreased
        book_url = f'/api/books/books/{self.book1.id}/'
        book_response = self.client.get(book_url)
        self.assertEqual(book_response.status_code, status.HTTP_200_OK)
        
        # Step 6: Return the book
        return_url = '/api/books/loans/return_book/'
        return_data = {'loan_id': loan_id}
        return_response = self.client.post(return_url, return_data, format='json')
        self.assertEqual(return_response.status_code, status.HTTP_200_OK)
        
        # Step 7: Admin manages users
        admin_login_url = '/api/users/login/'
        admin_login_data = {
            'email': 'admin@example.com',
            'password': 'adminpass123'
        }
        admin_login_response = self.client.post(admin_login_url, admin_login_data, format='json')
        admin_access_token = admin_login_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_access_token}')
        
        # Admin views all users
        users_url = '/api/users/list/'
        users_response = self.client.get(users_url)
        self.assertEqual(users_response.status_code, status.HTTP_200_OK)
        # Handle pagination
        users_data = users_response.data['results'] if 'results' in users_response.data else users_response.data
        self.assertGreaterEqual(len(users_data), 2)  # Admin + new user
    
    def test_multiple_users_borrowing_same_book(self):
        """Test multiple users borrowing the same book"""
        # Create multiple users
        user1 = User.objects.create_user(
            email='user1@example.com',
            password='user1pass123',
            first_name='User',
            last_name='One',
            role=self.normal_role
        )
        user2 = User.objects.create_user(
            email='user2@example.com',
            password='user2pass123',
            first_name='User',
            last_name='Two',
            role=self.normal_role
        )
        
        # User1 borrows book
        self.client.force_authenticate(user=user1)
        borrow_url = '/api/books/loans/borrow/'
        borrow_data = {'book_id': self.book1.id}
        response1 = self.client.post(borrow_url, borrow_data, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        
        # User2 borrows same book (should succeed if quantity > 1)
        self.client.force_authenticate(user=user2)
        response2 = self.client.post(borrow_url, borrow_data, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        
        # Both should have active loans
        self.client.force_authenticate(user=user1)
        my_loans_url = '/api/books/loans/my_loans/'
        loans1 = self.client.get(my_loans_url)
        self.assertEqual(len(loans1.data), 1)
        
        self.client.force_authenticate(user=user2)
        loans2 = self.client.get(my_loans_url)
        self.assertEqual(len(loans2.data), 1)
    
    def test_book_availability_updates_on_borrow_and_return(self):
        """Test that book availability updates correctly on borrow and return"""
        # Create book with quantity 1
        limited_book = Book.objects.create(
            title='Limited Book',
            author='Limited Author',
            isbn='9999999999999',
            quantity=1,
            price=19.99,
            status='available'
        )
        
        user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            role=self.normal_role
        )
        
        self.client.force_authenticate(user=user)
        
        # Borrow the book
        borrow_url = '/api/books/loans/borrow/'
        borrow_data = {'book_id': limited_book.id}
        borrow_response = self.client.post(borrow_url, borrow_data, format='json')
        self.assertEqual(borrow_response.status_code, status.HTTP_201_CREATED)
        
        # Check book is now unavailable
        book_url = f'/api/books/books/{limited_book.id}/'
        book_response = self.client.get(book_url)
        self.assertEqual(book_response.data['status'], 'unavailable')
        
        # Try to borrow again (should fail)
        borrow_response2 = self.client.post(borrow_url, borrow_data, format='json')
        self.assertEqual(borrow_response2.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Return the book
        loan_id = borrow_response.data['id']
        return_url = '/api/books/loans/return_book/'
        return_data = {'loan_id': loan_id}
        return_response = self.client.post(return_url, return_data, format='json')
        self.assertEqual(return_response.status_code, status.HTTP_200_OK)
        
        # Check book is available again
        book_response2 = self.client.get(book_url)
        self.assertEqual(book_response2.data['status'], 'available')
