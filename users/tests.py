from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Role, Permission

User = get_user_model()


class PermissionModelTest(TestCase):
    """Test cases for Permission model"""
    
    def setUp(self):
        self.permission = Permission.objects.create(
            name='Search Books',
            codename='search_books',
            description='Permission to search books'
        )
    
    def test_permission_creation(self):
        """Test creating a permission"""
        self.assertEqual(self.permission.name, 'Search Books')
        self.assertEqual(self.permission.codename, 'search_books')
        self.assertTrue(self.permission.id)
    
    def test_permission_str(self):
        """Test permission string representation"""
        self.assertEqual(str(self.permission), 'Search Books')
    
    def test_permission_unique_codename(self):
        """Test that codename must be unique"""
        with self.assertRaises(Exception):
            Permission.objects.create(
                name='Another Search',
                codename='search_books',
                description='Duplicate codename'
            )
    
    def test_permission_unique_name(self):
        """Test that name must be unique"""
        with self.assertRaises(Exception):
            Permission.objects.create(
                name='Search Books',
                codename='another_search',
                description='Duplicate name'
            )


class RoleModelTest(TestCase):
    """Test cases for Role model"""
    
    def setUp(self):
        self.permission = Permission.objects.create(
            name='Search Books',
            codename='search_books',
            description='Permission to search books'
        )
        self.role = Role.objects.create(
            name='guest',
            permission=self.permission,
            description='Guest user role'
        )
    
    def test_role_creation(self):
        """Test creating a role"""
        self.assertEqual(self.role.name, 'guest')
        self.assertEqual(self.role.permission, self.permission)
        self.assertTrue(self.role.id)
    
    def test_role_str(self):
        """Test role string representation"""
        self.assertEqual(str(self.role), 'guest')
    
    def test_role_unique_name(self):
        """Test that role name must be unique"""
        with self.assertRaises(Exception):
            Role.objects.create(
                name='guest',
                permission=self.permission,
                description='Duplicate role'
            )
    
    def test_role_permission_relationship(self):
        """Test role-permission relationship"""
        self.assertEqual(self.role.permission, self.permission)
        self.assertIn(self.role, self.permission.roles.all())


class UserModelTest(TestCase):
    """Test cases for User model"""
    
    def setUp(self):
        self.permission = Permission.objects.create(
            name='Search Books',
            codename='search_books',
            description='Permission to search books'
        )
        self.role = Role.objects.create(
            name='normal',
            permission=self.permission,
            description='Normal user role'
        )
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            role=self.role
        )
    
    def test_user_creation(self):
        """Test creating a user"""
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.first_name, 'Test')
        self.assertEqual(self.user.last_name, 'User')
        self.assertEqual(self.user.role, self.role)
        self.assertTrue(self.user.is_active)
        self.assertFalse(self.user.is_staff)
        self.assertFalse(self.user.is_superuser)
    
    def test_user_str(self):
        """Test user string representation"""
        self.assertEqual(str(self.user), 'test@example.com')
    
    def test_user_get_full_name(self):
        """Test get_full_name method"""
        self.assertEqual(self.user.get_full_name(), 'Test User')
    
    def test_user_has_role(self):
        """Test has_role method"""
        self.assertTrue(self.user.has_role('normal'))
        self.assertTrue(self.user.has_role('NORMAL'))
        self.assertFalse(self.user.has_role('admin'))
        self.assertFalse(self.user.has_role('guest'))
    
    def test_user_has_role_without_role(self):
        """Test has_role when user has no role"""
        user_no_role = User.objects.create_user(
            email='norole@example.com',
            password='testpass123',
            first_name='No',
            last_name='Role'
        )
        self.assertFalse(user_no_role.has_role('normal'))
    
    def test_user_email_unique(self):
        """Test that email must be unique"""
        with self.assertRaises(Exception):
            User.objects.create_user(
                email='test@example.com',
                password='testpass123',
                first_name='Another',
                last_name='User'
            )
    
    def test_user_manager_create_user(self):
        """Test UserManager create_user method"""
        user = User.objects.create_user(
            email='newuser@example.com',
            password='newpass123',
            first_name='New',
            last_name='User'
        )
        self.assertTrue(user.check_password('newpass123'))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
    
    def test_user_manager_create_superuser(self):
        """Test UserManager create_superuser method"""
        superuser = User.objects.create_superuser(
            email='admin@example.com',
            password='adminpass123',
            first_name='Admin',
            last_name='User'
        )
        self.assertTrue(superuser.is_staff)
        self.assertTrue(superuser.is_superuser)
        self.assertTrue(superuser.check_password('adminpass123'))
    
    def test_user_manager_create_superuser_validation(self):
        """Test superuser creation validation"""
        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                email='admin2@example.com',
                password='adminpass123',
                first_name='Admin',
                last_name='User',
                is_staff=False
            )
        
        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                email='admin3@example.com',
                password='adminpass123',
                first_name='Admin',
                last_name='User',
                is_superuser=False
            )
    
    def test_user_password_hashing(self):
        """Test that password is hashed"""
        self.assertNotEqual(self.user.password, 'testpass123')
        self.assertTrue(self.user.check_password('testpass123'))
        self.assertFalse(self.user.check_password('wrongpass'))


class UserSerializerTest(TestCase):
    """Test cases for User serializers"""
    
    def setUp(self):
        self.permission = Permission.objects.create(
            name='Search Books',
            codename='search_books',
            description='Permission to search books'
        )
        self.role = Role.objects.create(
            name='normal',
            permission=self.permission,
            description='Normal user role'
        )
        self.user_data = {
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'User',
            'password': 'testpass123'
        }
    
    def test_user_signup_serializer_valid(self):
        """Test UserSignupSerializer with valid data"""
        from .serializers import UserSignupSerializer
        
        data = {
            **self.user_data,
            'password2': 'testpass123'
        }
        serializer = UserSignupSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(user.email, 'test@example.com')
        self.assertEqual(user.role.name.lower(), 'normal')
        self.assertTrue(user.check_password('testpass123'))
    
    def test_user_signup_serializer_password_mismatch(self):
        """Test UserSignupSerializer with password mismatch"""
        from .serializers import UserSignupSerializer
        
        data = {
            **self.user_data,
            'password2': 'differentpass'
        }
        serializer = UserSignupSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('password', serializer.errors)
    
    def test_user_serializer_read(self):
        """Test UserSerializer read operations"""
        from .serializers import UserSerializer
        
        user = User.objects.create_user(
            email='read@example.com',
            password='testpass123',
            first_name='Read',
            last_name='User',
            role=self.role
        )
        serializer = UserSerializer(user)
        self.assertEqual(serializer.data['email'], 'read@example.com')
        self.assertEqual(serializer.data['first_name'], 'Read')
        self.assertIn('role', serializer.data)
    
    def test_user_serializer_update(self):
        """Test UserSerializer update operations"""
        from .serializers import UserSerializer
        
        user = User.objects.create_user(
            email='update@example.com',
            password='testpass123',
            first_name='Update',
            last_name='User',
            role=self.role
        )
        serializer = UserSerializer(
            instance=user,
            data={'first_name': 'Updated', 'last_name': 'Name'},
            partial=True
        )
        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()
        self.assertEqual(updated_user.first_name, 'Updated')
    
    def test_user_serializer_password_update(self):
        """Test UserSerializer password update"""
        from .serializers import UserSerializer
        
        user = User.objects.create_user(
            email='passupdate@example.com',
            password='oldpass123',
            first_name='Pass',
            last_name='Update',
            role=self.role
        )
        serializer = UserSerializer(
            instance=user,
            data={'password': 'newpass123'},
            partial=True
        )
        self.assertTrue(serializer.is_valid())
        updated_user = serializer.save()
        self.assertTrue(updated_user.check_password('newpass123'))
        self.assertFalse(updated_user.check_password('oldpass123'))


class UserViewTest(APITestCase):
    """Test cases for User views"""
    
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
    
    def test_signup_view(self):
        """Test user signup endpoint"""
        url = '/api/users/signup/'
        data = {
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'newpass123',
            'password2': 'newpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('user', response.data)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['email'], 'newuser@example.com')
    
    def test_signup_view_invalid_data(self):
        """Test user signup with invalid data"""
        url = '/api/users/signup/'
        data = {
            'email': 'invalid-email',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'short',
            'password2': 'short'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_signup_view_password_mismatch(self):
        """Test user signup with password mismatch"""
        url = '/api/users/signup/'
        data = {
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password': 'newpass123',
            'password2': 'differentpass'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_login_view(self):
        """Test user login endpoint"""
        url = '/api/users/login/'
        data = {
            'email': 'normal@example.com',
            'password': 'normalpass123'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertIn('user', response.data)
    
    def test_login_view_invalid_credentials(self):
        """Test login with invalid credentials"""
        url = '/api/users/login/'
        data = {
            'email': 'normal@example.com',
            'password': 'wrongpassword'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('error', response.data)
    
    def test_logout_view(self):
        """Test user logout endpoint"""
        # Login first
        url = '/api/users/login/'
        data = {
            'email': 'normal@example.com',
            'password': 'normalpass123'
        }
        login_response = self.client.post(url, data, format='json')
        refresh_token = login_response.data['refresh']
        
        # Logout
        url = '/api/users/logout/'
        self.client.force_authenticate(user=self.normal_user)
        data = {'refresh': refresh_token}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('message', response.data)
    
    def test_user_profile_view_get(self):
        """Test get user profile"""
        url = '/api/users/profile/'
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'normal@example.com')
    
    def test_user_profile_view_update(self):
        """Test update user profile"""
        url = '/api/users/profile/'
        self.client.force_authenticate(user=self.normal_user)
        data = {
            'first_name': 'Updated',
            'last_name': 'Name'
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.normal_user.refresh_from_db()
        self.assertEqual(self.normal_user.first_name, 'Updated')
    
    def test_user_list_view_admin_only(self):
        """Test user list view (admin only)"""
        url = '/api/users/list/'
        
        # Normal user should be forbidden
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Admin user should succeed
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Handle pagination
        if 'results' in response.data:
            self.assertIsInstance(response.data['results'], list)
        else:
            self.assertIsInstance(response.data, list)
    
    def test_user_detail_view_admin_only(self):
        """Test user detail view (admin only)"""
        url = f'/api/users/{self.normal_user.id}/'
        
        # Normal user should be forbidden
        self.client.force_authenticate(user=self.normal_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # Admin user should succeed
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['email'], 'normal@example.com')
    
    def test_user_detail_view_update(self):
        """Test update user (admin only)"""
        url = f'/api/users/{self.normal_user.id}/'
        self.client.force_authenticate(user=self.admin_user)
        data = {
            'first_name': 'AdminUpdated',
            'last_name': 'Name'
        }
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.normal_user.refresh_from_db()
        self.assertEqual(self.normal_user.first_name, 'AdminUpdated')
    
    def test_user_detail_view_delete(self):
        """Test delete user (admin only)"""
        test_user = User.objects.create_user(
            email='todelete@example.com',
            password='testpass123',
            first_name='To',
            last_name='Delete',
            role=self.normal_role
        )
        url = f'/api/users/{test_user.id}/'
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(id=test_user.id).exists())
