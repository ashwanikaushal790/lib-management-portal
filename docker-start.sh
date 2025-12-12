#!/bin/bash

# Docker Quick Start Script for Library Management System

echo "🚀 Starting Library Management System with Docker..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Build and start containers
echo "📦 Building and starting containers..."
docker-compose up --build -d

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 5

# Run migrations
echo "🔄 Running migrations..."
docker-compose exec -T web python manage.py migrate

# Setup roles and permissions
echo "👥 Setting up roles and permissions..."
docker-compose exec -T web python manage.py setup_roles

echo ""
echo "✅ Setup complete!"
echo ""
echo "📚 Access the application:"
echo "   - API: http://localhost:8000"
echo "   - Swagger UI: http://localhost:8000/swagger/"
echo "   - Admin: http://localhost:8000/admin/"
echo ""
echo "To create a superuser, run:"
echo "   docker-compose exec web python manage.py createsuperuser"
echo ""
echo "To view logs, run:"
echo "   docker-compose logs -f"
echo ""
echo "To stop the containers, run:"
echo "   docker-compose down"

