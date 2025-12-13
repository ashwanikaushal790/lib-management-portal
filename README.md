# Library Management System

A Django REST Framework application for managing a library system where users can search for books and borrow them. The system includes role-based access control with three user types: Guest, Normal, and Admin.

## Features

- **User Authentication**: JWT-based authentication with signup, login, and logout
- **Role-Based Access Control**: Three user roles (Guest, Normal, Admin) with different permissions
- **Book Management**: CRUD operations for books (Admin only)
- **Book Search**: Search functionality available to all users (including guests)
- **Borrow/Return System**: Users can borrow and return books
- **API Documentation**: Swagger UI for all APIs
- **PostgreSQL Database**: Uses PostgreSQL as the database backend

## User Roles

1. **Guest User**: Can only search for books (no authentication required for search)
2. **Normal User**: Can search and borrow books (requires signup/login)
3. **Admin User**: Can manage books (add/update/delete), manage users, and perform all operations

## Project Structure

```
lib_management/
├── lib_management/          # Main project directory
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL configuration
│   └── ...
├── users/                   # User app
│   ├── models.py            # User, Role, Permission models
│   ├── views.py             # Authentication and user management views
│   ├── serializers.py       # User serializers
│   ├── permissions.py       # Custom permission classes
│   └── ...
├── books/                   # Books app
│   ├── models.py            # Book and Loan models
│   ├── views.py             # Book and loan management views
│   ├── serializers.py       # Book serializers
│   ├── permissions.py       # Book and loan permissions
│   └── ...
└── requirements.txt         # Python dependencies
```

## Installation

### Prerequisites

- Python 3.8 or higher
- PostgreSQL 12 or higher
- pip

### Setup Steps

1. **Clone the repository** (if applicable) or navigate to the project directory:
   ```bash
   cd lib_management
   ```

2. **Create a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL database**:
   - Create a PostgreSQL database:
     ```sql
     CREATE DATABASE library_db;
     ```
   - Update database credentials in `lib_management/settings.py` or set environment variables:
     ```bash
     export DB_NAME=library_db
     export DB_USER=postgres
     export DB_PASSWORD=your_password
     export DB_HOST=localhost
     export DB_PORT=5432
     ```

5. **Run migrations**:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Set up initial roles and permissions**:
   ```bash
   python manage.py setup_roles
   ```

7. **Create a superuser** (optional, for Django admin):
   ```bash
   python manage.py createsuperuser
   ```

8. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

9. **Access the application**:
   - API Base URL: `http://127.0.0.1:8000/`
   - Swagger UI: `http://127.0.0.1:8000/swagger/`
   - ReDoc: `http://127.0.0.1:8000/redoc/`
   - Django Admin: `http://127.0.0.1:8000/admin/`

## API Endpoints

### User Management

- `POST /api/users/signup/` - Register a new user (creates Normal user by default)
- `POST /api/users/login/` - Login and get JWT tokens
- `POST /api/users/logout/` - Logout (blacklist refresh token)
- `GET /api/users/profile/` - Get current user profile
- `PUT /api/users/profile/` - Update current user profile
- `GET /api/users/list/` - List all users (Admin only)
- `GET /api/users/<id>/` - Get user details (Admin only)
- `PUT /api/users/<id>/` - Update user (Admin only)
- `DELETE /api/users/<id>/` - Delete user (Admin only)
- `GET /api/users/roles/` - List all roles (Admin only)
- `GET /api/users/permissions/` - List all permissions (Admin only)

### Book Management

- `GET /api/books/books/` - List all books (with filters: status, author, title)
- `GET /api/books/books/search/?q=<query>` - Search books by title, author, or ISBN (Available to all)
- `GET /api/books/books/<id>/` - Get book details
- `POST /api/books/books/` - Create a new book (Admin only)
- `PUT /api/books/books/<id>/` - Update a book (Admin only)
- `PATCH /api/books/books/<id>/` - Partially update a book (Admin only)
- `DELETE /api/books/books/<id>/` - Delete a book (Admin only)

### Loan Management

- `GET /api/books/loans/` - List all loans (Admin sees all, users see only their loans)
- `GET /api/books/loans/<id>/` - Get loan details
- `POST /api/books/loans/borrow/` - Borrow a book (Normal users and Admin)
- `POST /api/books/loans/return_book/` - Return a borrowed book
- `GET /api/books/loans/my_loans/` - Get current user's loans
- `PUT /api/books/loans/<id>/` - Update a loan (Admin only)
- `DELETE /api/books/loans/<id>/` - Delete a loan (Admin only)

## Authentication

The API uses JWT (JSON Web Token) authentication. To authenticate:

1. Login using `/api/users/login/` to get access and refresh tokens
2. Include the access token in the Authorization header:
   ```
   Authorization: Bearer <access_token>
   ```

## Usage Examples

### 1. Signup
```bash
curl -X POST http://127.0.0.1:8000/api/users/signup/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "password": "securepassword123",
    "password2": "securepassword123"
  }'
```

### 2. Login
```bash
curl -X POST http://127.0.0.1:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

### 3. Search Books (No authentication required)
```bash
curl -X GET "http://127.0.0.1:8000/api/books/books/search/?q=python"
```

### 4. Borrow a Book
```bash
curl -X POST http://127.0.0.1:8000/api/books/loans/borrow/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{
    "book_id": 1
  }'
```

### 5. Return a Book
```bash
curl -X POST http://127.0.0.1:8000/api/books/loans/return_book/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{
    "loan_id": 1
  }'
```

## Database Models

### User Models
- **Permission**: Defines permissions (search_books, borrow_books, manage_books, manage_users)
- **Role**: Defines roles (guest, normal, admin) with associated permissions
- **User**: Custom user model with email authentication and role assignment

### Book Models
- **Book**: Contains book information (title, author, ISBN, quantity, price, description, page_count, status)
- **Loan**: Tracks book borrowings (user, book, borrow_date, return_date, status)

## Testing

The project includes comprehensive unit tests and integration tests covering models, serializers, views, and complete API workflows.

### Test Coverage

The test suite includes **67 tests** across 3 test files:

- **`users/tests.py`** (35 tests): User models, serializers, and views
- **`books/tests.py`** (24 tests): Book models, serializers, and views
- **`integration_tests.py`** (8 tests): End-to-end workflow tests

### Running Tests

#### Run All Tests
```bash
# Using Docker (Recommended)
docker-compose exec web python manage.py test

# Or locally (if virtual environment is set up)
python manage.py test
```

#### Run Specific Test Files
```bash
# User tests
docker-compose exec web python manage.py test users.tests

# Book tests
docker-compose exec web python manage.py test books.tests

# Integration tests
docker-compose exec web python manage.py test integration_tests
```

#### Run Specific Test Classes
```bash
# User model tests
docker-compose exec web python manage.py test users.tests.UserModelTest

# Book view tests
docker-compose exec web python manage.py test books.tests.BookViewTest
```

#### Run Specific Test Methods
```bash
# Single test method
docker-compose exec web python manage.py test users.tests.UserModelTest.test_user_creation
```

#### Test Verbosity Options
```bash
# Verbose output (shows test names as they run)
docker-compose exec web python manage.py test --verbosity=2

# Quiet output (only shows failures)
docker-compose exec web python manage.py test --verbosity=0
```

### Test Categories

#### Unit Tests

**Model Tests:**
- User model (creation, validation, relationships, methods)
- Role model (creation, relationships, constraints)
- Permission model (creation, uniqueness)
- Book model (creation, availability logic, constraints)
- Loan model (creation, return logic, relationships)

**Serializer Tests:**
- User serializers (signup, login, profile update)
- Book serializers (CRUD operations)
- Loan serializers (borrow, return validation)

**View Tests:**
- Authentication endpoints (signup, login, logout)
- User management (profile, admin operations)
- Book management (CRUD, search, filters)
- Loan management (borrow, return, list)

#### Integration Tests

- Complete user registration and login workflows
- Book search and borrowing workflows
- Admin book management workflows
- End-to-end library management scenarios
- Multiple users borrowing same book
- Book availability updates

### Test Examples

#### Example: Testing User Signup
```python
def test_signup_view(self):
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
    self.assertIn('access', response.data)
```

#### Example: Testing Book Borrow
```python
def test_borrow_book_view(self):
    url = '/api/books/loans/borrow/'
    self.client.force_authenticate(user=self.normal_user)
    data = {'book_id': self.book1.id}
    response = self.client.post(url, data, format='json')
    self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    self.assertEqual(response.data['status'], 'borrowed')
```

### Test Statistics

- **Total Tests**: 67
- **Test Files**: 3
- **Coverage**: Models, Serializers, Views, Integration workflows
- **All tests passing**: ✅

### Manual API Testing

You can also test the APIs manually using:
- **Swagger UI** at `/swagger/` - Interactive API documentation
- **ReDoc** at `/redoc/` - Alternative API documentation
- **curl commands** - Command-line testing
- **Postman** or any API client - GUI-based testing

For detailed testing documentation, see [TESTING.md](TESTING.md).

## Notes

- Guest users can search books without authentication
- Normal users must signup/login to borrow books
- Admin users can manage all books and users
- Book availability is automatically updated based on active loans
- JWT tokens expire after 1 hour (access) and 1 day (refresh)

## Docker Deployment

### Using Docker Compose (Recommended)

1. **Build and start containers:**
   ```bash
   docker-compose up --build
   ```

2. **Run migrations and setup:**
   ```bash
   docker-compose exec web python manage.py migrate
   docker-compose exec web python manage.py setup_roles
   ```

3. **Create superuser:**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

4. **Access the application:**
   - API: http://localhost:8000
   - Swagger UI: http://localhost:8000/swagger/

### Using Docker only

1. **Build the image:**
   ```bash
   docker build -t library-management .
   ```

2. **Run with PostgreSQL:**
   ```bash
   docker run -d \
     --name library-app \
     -p 8000:8000 \
     -e DB_NAME=library_db \
     -e DB_USER=postgres \
     -e DB_PASSWORD=postgres \
     -e DB_HOST=host.docker.internal \
     -e SECRET_KEY=your-secret-key \
     library-management
   ```

## Heroku Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed Heroku deployment instructions.

Quick steps:
1. Install Heroku CLI and login
2. Create app: `heroku create your-app-name`
3. Add PostgreSQL: `heroku addons:create heroku-postgresql:hobby-dev`
4. Set config vars: `heroku config:set SECRET_KEY=your-secret-key`
5. Deploy: `git push heroku main`
6. Run migrations: `heroku run python manage.py migrate && heroku run python manage.py setup_roles`

## License

This project is open source and available under the MIT License.

