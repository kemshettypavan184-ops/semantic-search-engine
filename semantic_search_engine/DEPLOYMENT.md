# Semantic Search Engine - Production Deployment Guide

## 📦 Production Deployment

This guide covers deploying the Semantic Search Engine to a production environment.

## 🏗️ Deployment Options

### Option 1: Docker Compose (Recommended for Small-Medium Scale)

#### Prerequisites
- Server with 8GB+ RAM
- Docker and Docker Compose installed
- Domain name (for SSL)
- Nginx reverse proxy (optional but recommended)

#### Step 1: Prepare Server
```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

#### Step 2: Prepare Application
```bash
# Clone repository
git clone <your-repo> semantic_search_engine
cd semantic_search_engine

# Create production .env file
cp .env.example .env

# Edit .env with production settings
nano .env
```

#### Production .env Configuration
```env
# Django
SECRET_KEY=<generate-secure-key>  # Use: python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgresql://user:password@postgres:5432/semantic_search

# Redis
REDIS_URL=redis://redis:6379/1

# Security
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True

# CORS
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Email (optional, for notifications)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

#### Step 3: Configure Docker Compose for Production
```bash
# Create production docker-compose file
cp docker-compose.yml docker-compose.prod.yml
```

Edit `docker-compose.prod.yml`:
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    restart: always
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - app-network

  redis:
    image: redis:7-alpine
    restart: always
    networks:
      - app-network
    command: redis-server --requirepass ${REDIS_PASSWORD}

  django:
    build:
      context: ./backend
      dockerfile: Dockerfile
    restart: always
    environment:
      - DEBUG=False
      - ALLOWED_HOSTS=${ALLOWED_HOSTS}
      - DATABASE_URL=postgresql://${DB_USER}:${DB_PASSWORD}@postgres:5432/${DB_NAME}
      - REDIS_URL=redis://:${REDIS_PASSWORD}@redis:6379/1
    depends_on:
      - postgres
      - redis
    networks:
      - app-network
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/media

  streamlit:
    build:
      context: ./ui
      dockerfile: Dockerfile
    restart: always
    networks:
      - app-network
    depends_on:
      - django

  nginx:
    image: nginx:alpine
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - static_volume:/app/staticfiles:ro
    depends_on:
      - django
      - streamlit
    networks:
      - app-network

volumes:
  postgres_data:
  static_volume:
  media_volume:

networks:
  app-network:
    driver: bridge
```

#### Step 4: Setup Nginx
Create `nginx/nginx.conf`:
```nginx
events {
    worker_connections 1024;
}

http {
    upstream django {
        server django:8000;
    }

    upstream streamlit {
        server streamlit:8501;
    }

    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;
        
        # Redirect HTTP to HTTPS
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name yourdomain.com www.yourdomain.com;

        # SSL Certificate
        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;

        # Security headers
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;

        # Backend API
        location /api/ {
            proxy_pass http://django;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Django admin
        location /admin/ {
            proxy_pass http://django;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Static files
        location /static/ {
            alias /app/staticfiles/;
            expires 30d;
        }

        # Streamlit frontend
        location / {
            proxy_pass http://streamlit;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
        }
    }
}
```

#### Step 5: Setup SSL Certificate (Let's Encrypt)
```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx -y

# Get certificate
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Copy certificates
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/
sudo chown $USER nginx/ssl/*
```

#### Step 6: Start Services
```bash
# Pull latest changes
git pull

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Initialize database
docker-compose -f docker-compose.prod.yml exec django python manage.py migrate

# Create superuser
docker-compose -f docker-compose.prod.yml exec django python manage.py createsuperuser

# Collect static files
docker-compose -f docker-compose.prod.yml exec django python manage.py collectstatic --noinput

# Load initial data (optional)
docker-compose -f docker-compose.prod.yml exec django python manage.py ingest_documents data/sample_documents.json
```

### Option 2: Kubernetes Deployment

For large-scale deployments, see the Kubernetes manifests in `k8s/` directory.

### Option 3: Cloud Platform

#### AWS ECS + RDS
- Create RDS PostgreSQL instance
- Push Docker images to ECR
- Create ECS tasks for Django and Streamlit
- Setup ALB for routing

#### Google Cloud Run
- Containerize application
- Deploy to Cloud Run
- Use Cloud SQL for database
- Use Cloud Memorystore for Redis

#### Azure Container Instances
- Deploy containers to ACI
- Use Azure Database for PostgreSQL
- Use Azure Cache for Redis

## 🔐 Security Best Practices

### 1. Environment Variables
- Never commit `.env` file
- Use secure secret management (e.g., AWS Secrets Manager)
- Rotate credentials regularly

### 2. Database
```python
# settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME'),
        'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'),
        'HOST': os.getenv('DB_HOST'),
        'PORT': os.getenv('DB_PORT'),
    }
}

# Enable SSL for database connections
if not DEBUG:
    DATABASES['default']['OPTIONS'] = {
        'sslmode': 'require',
    }
```

### 3. Django Security Settings
```python
# settings.py
SECURE_SSL_REDIRECT = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG
SECURE_HSTS_PRELOAD = not DEBUG
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_SECURITY_POLICY = {
    'default-src': ["'self'"],
    'script-src': ["'self'", "'unsafe-inline'"],
    'style-src': ["'self'", "'unsafe-inline'"],
}
```

### 4. API Security
```python
# views.py
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle

class AnonRateThrottle(AnonRateThrottle):
    rate = '100/hour'

class UserRateThrottle(UserRateThrottle):
    rate = '1000/hour'

# Apply to viewsets
class DocumentViewSet(viewsets.ModelViewSet):
    throttle_classes = [AnonRateThrottle, UserRateThrottle]
```

## 📊 Monitoring & Logging

### Application Monitoring
```bash
# View logs
docker-compose logs -f django
docker-compose logs -f streamlit

# Monitor resource usage
docker stats
```

### Setup Logging
```python
# settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/django/app.log',
            'maxBytes': 1024 * 1024 * 10,  # 10MB
            'backupCount': 10,
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'INFO',
    },
}
```

## 🔄 CI/CD Pipeline

### GitHub Actions Example
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Build and push Docker images
        run: |
          docker build -t app:latest ./backend
          docker tag app:latest $REGISTRY/app:latest
          docker push $REGISTRY/app:latest
      
      - name: Deploy to server
        run: |
          ssh user@server 'cd semantic_search_engine && docker-compose pull && docker-compose up -d'
```

## 🚀 Performance Optimization

### Database Optimization
```sql
-- Create indexes
CREATE INDEX idx_document_created ON api_document(created_at);
CREATE INDEX idx_search_query_created ON api_searchquery(created_at);
CREATE INDEX idx_document_title ON api_document(title);
```

### Caching Strategy
- Cache embeddings for frequently searched terms
- Use Redis for session caching
- Implement CDN for static files

### Load Balancing
- Use Nginx or HAProxy for load balancing
- Scale Django workers with Gunicorn
- Use read replicas for database

## 📈 Scalability

### Horizontal Scaling
```bash
# Run multiple Django workers
gunicorn search_engine.wsgi:application \
    --workers 4 \
    --threads 2 \
    --worker-class gthread \
    --bind 0.0.0.0:8000
```

### Database Scaling
- Use read replicas
- Enable connection pooling
- Archive old search queries

### Cache Scaling
- Use Redis cluster
- Implement cache warm-up strategy

## 🛡️ Backup & Recovery

### Database Backups
```bash
# Automated daily backup
0 2 * * * docker-compose exec postgres pg_dump -U user semantic_search > /backups/db_$(date +\%Y\%m\%d).sql

# Restore from backup
docker-compose exec postgres psql -U user semantic_search < backup.sql
```

### Document Backups
```bash
# Backup documents
docker-compose exec django python manage.py dumpdata api > documents.json

# Restore documents
docker-compose exec django python manage.py loaddata documents.json
```

## 🆘 Troubleshooting

### High CPU Usage
- Check for slow queries: `EXPLAIN ANALYZE`
- Monitor embeddings generation
- Optimize model serving

### Memory Issues
- Monitor Redis memory
- Implement cache eviction policy
- Use smaller embedding models

### Network Issues
- Check firewall rules
- Verify DNS configuration
- Monitor connection limits

## 📞 Support

For deployment issues:
- Check logs: `docker-compose logs`
- Review Django documentation
- Consult deployment guides for your platform

---

**Version**: 1.0.0
**Last Updated**: April 2026
