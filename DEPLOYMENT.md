# Deployment Guide

This guide covers deploying the Library Management System using Docker and Heroku.

## Docker Deployment

### Prerequisites
- Docker installed
- Docker Compose installed

### Running with Docker Compose

1. **Build and start containers:**
   ```bash
   docker-compose up --build
   ```

2. **Run migrations and setup (if not done automatically):**
   ```bash
   docker-compose exec web python manage.py migrate
   docker-compose exec web python manage.py setup_roles
   ```

3. **Create superuser (optional):**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

4. **Access the application:**
   - API: http://localhost:8000
   - Swagger UI: http://localhost:8000/swagger/
   - Admin: http://localhost:8000/admin/

### Running with Docker only

1. **Build the image:**
   ```bash
   docker build -t library-management .
   ```

2. **Run the container:**
   ```bash
   docker run -d \
     --name library-app \
     -p 8000:8000 \
     -e DB_NAME=library_db \
     -e DB_USER=postgres \
     -e DB_PASSWORD=postgres \
     -e DB_HOST=host.docker.internal \
     -e DB_PORT=5432 \
     -e SECRET_KEY=your-secret-key \
     library-management
   ```

### Docker Environment Variables

- `DB_NAME`: PostgreSQL database name (default: library_db)
- `DB_USER`: PostgreSQL user (default: postgres)
- `DB_PASSWORD`: PostgreSQL password (default: postgres)
- `DB_HOST`: PostgreSQL host (default: localhost)
- `DB_PORT`: PostgreSQL port (default: 5432)
- `SECRET_KEY`: Django secret key
- `DEBUG`: Set to 'True' for development (default: False)
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts

## Heroku Deployment

### Prerequisites
- Heroku CLI installed
- Heroku account
- Git repository

### Deployment Steps

1. **Login to Heroku:**
   ```bash
   heroku login
   ```

2. **Create a new Heroku app:**
   ```bash
   heroku create your-app-name
   ```

3. **Add PostgreSQL addon:**
   ```bash
   heroku addons:create heroku-postgresql:hobby-dev
   ```

4. **Set environment variables:**
   ```bash
   heroku config:set SECRET_KEY=your-secret-key-here
   heroku config:set DEBUG=False
   heroku config:set ALLOWED_HOSTS=your-app-name.herokuapp.com
   ```

5. **Deploy to Heroku:**
   ```bash
   git push heroku main
   ```

6. **Run migrations:**
   ```bash
   heroku run python manage.py migrate
   heroku run python manage.py setup_roles
   ```

7. **Create superuser:**
   ```bash
   heroku run python manage.py createsuperuser
   ```

8. **Open your app:**
   ```bash
   heroku open
   ```

### Heroku Environment Variables

Set these in Heroku dashboard or via CLI:

- `SECRET_KEY`: Django secret key (required)
- `DEBUG`: Set to 'False' for production
- `ALLOWED_HOSTS`: Your Heroku app domain
- `DATABASE_URL`: Automatically set by Heroku PostgreSQL addon

### Heroku Post-Deployment

After deployment, you may want to:

1. **Scale dynos:**
   ```bash
   heroku ps:scale web=1
   ```

2. **View logs:**
   ```bash
   heroku logs --tail
   ```

3. **Run management commands:**
   ```bash
   heroku run python manage.py <command>
   ```

## Production Checklist

- [ ] Set `DEBUG=False` in production
- [ ] Set a strong `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` properly
- [ ] Set up PostgreSQL database
- [ ] Configure static files (WhiteNoise is included)
- [ ] Set up SSL/HTTPS
- [ ] Configure CORS if needed
- [ ] Set up logging
- [ ] Configure backup strategy
- [ ] Set up monitoring

## Environment-Specific Settings

The application automatically detects the environment:

- **Heroku**: Uses `DATABASE_URL` environment variable
- **Docker**: Uses `DB_*` environment variables
- **Local Development**: Falls back to SQLite

## Troubleshooting

### Docker Issues

- **Port already in use**: Change the port mapping in `docker-compose.yml`
- **Database connection failed**: Check PostgreSQL container is running
- **Permission denied**: Check file permissions in the project directory

### Heroku Issues

- **Build fails**: Check `requirements.txt` and `Procfile`
- **Database errors**: Ensure PostgreSQL addon is provisioned
- **Static files not loading**: Run `python manage.py collectstatic` locally first

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Heroku Python Support](https://devcenter.heroku.com/articles/python-support)
- [Django Deployment Checklist](https://docs.djangoproject.com/en/4.2/howto/deployment/checklist/)

