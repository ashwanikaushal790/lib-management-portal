#!/bin/bash

# Library Management System Setup Script

echo "Setting up Library Management System..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "Running migrations..."
python manage.py makemigrations
python manage.py migrate

# Set up roles and permissions
echo "Setting up roles and permissions..."
python manage.py setup_roles

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. Create a superuser: python manage.py createsuperuser"
echo "2. Run the server: python manage.py runserver"
echo "3. Access Swagger UI: http://127.0.0.1:8000/swagger/"
echo ""
echo "Note: Make sure PostgreSQL is running and the database is created."

