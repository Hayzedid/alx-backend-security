# ALX Backend Security - IP Tracking System

A comprehensive Django-based IP tracking and security system that provides middleware for logging requests, blocking malicious IPs, rate limiting, geolocation analytics, and anomaly detection.

## Features

### ✅ Task 0: Basic IP Logging Middleware
- **Middleware**: `IPTrackingMiddleware` logs IP address, timestamp, and path for every request
- **Model**: `RequestLog` stores request details with geolocation data
- **Admin Interface**: Full admin panel for viewing and managing request logs

### ✅ Task 1: IP Blacklisting
- **Model**: `BlockedIP` stores blacklisted IP addresses with reasons
- **Middleware**: Automatically blocks requests from blacklisted IPs (403 Forbidden)
- **Management Command**: `python manage.py block_ip <ip_address>` to add/remove IPs from blacklist
- **Caching**: Blocked IP status cached for performance

### ✅ Task 2: IP Geolocation Analytics
- **Geolocation**: Automatic country and city detection using ip-api.com
- **Caching**: Geolocation data cached for 24 hours to reduce API calls
- **Enhanced Logging**: Request logs include location information
- **Private IP Handling**: Skips geolocation for local/private IP addresses

### ✅ Task 3: Rate Limiting by IP
- **Rate Limits**: 
  - Anonymous users: 5 requests/minute
  - Authenticated users: 10 requests/minute
  - Admin endpoints: 5 requests/minute
- **Views**: Login, dashboard, and admin statistics with rate limiting
- **Configuration**: Uses django-ratelimit with cache backend

### ✅ Task 4: Anomaly Detection
- **Celery Tasks**: Hourly background tasks for suspicious activity detection
- **Detection Rules**:
  - High volume: >100 requests/hour
  - Sensitive path access: ≥5 requests to /admin, /login endpoints
  - Path scanning: ≥20 unique paths in 30+ requests
- **Model**: `SuspiciousIP` tracks flagged IPs with reasons
- **Cleanup**: Automatic cleanup of old logs (30+ days)

## Installation & Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 3. Redis Setup (for Celery)
```bash
# Install Redis server
# Windows: Download from https://redis.io/download
# Ubuntu: sudo apt-get install redis-server
# macOS: brew install redis

# Start Redis server
redis-server
```

### 4. Run Django Development Server
```bash
python manage.py runserver
```

### 5. Start Celery Worker (separate terminal)
```bash
celery -A alx_backend_security worker --loglevel=info
```

### 6. Start Celery Beat (separate terminal)
```bash
celery -A alx_backend_security beat --loglevel=info
```

## Usage

### Management Commands

#### Block/Unblock IP Addresses
```bash
# Block an IP
python manage.py block_ip 192.168.1.100 --reason "Suspicious activity"

# Unblock an IP
python manage.py block_ip 192.168.1.100 --unblock
```

### API Endpoints

- `POST /api/login/` - Login with rate limiting (5/min)
- `GET /api/dashboard/` - Dashboard for authenticated users (10/min)
- `GET /api/admin-stats/` - Admin statistics (5/min)
- `GET /api/health/` - Health check (no rate limit)

### Admin Interface

Access the Django admin at `/admin/` to:
- View request logs with geolocation data
- Manage blocked IPs
- Review and resolve suspicious IP flags
- Monitor system statistics

## Configuration

### Rate Limiting
Configure in `settings.py`:
```python
RATELIMIT_USE_CACHE = 'default'
RATELIMIT_ENABLE = True
```

### Caching
Uses local memory cache by default. For production, consider Redis:
```python
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}
```

### Celery Configuration
```python
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
```

## Monitoring & Logging

### Log Files
- Security events logged to `security.log`
- Console output for development
- Structured logging with timestamps and context

### Celery Tasks
- **Anomaly Detection**: Runs hourly
- **Log Cleanup**: Runs daily
- **Security Reports**: Runs daily

### Admin Actions
- Mark suspicious IPs as resolved
- Bulk operations on request logs
- Filter and search capabilities

## Security Features

### Middleware Protection
- Automatic IP blocking
- Request logging with geolocation
- Performance optimized with caching

### Rate Limiting
- IP-based rate limiting
- Different limits for authenticated/anonymous users
- Automatic blocking when limits exceeded

### Anomaly Detection
- Machine learning-inspired detection rules
- Automatic flagging of suspicious behavior
- Historical analysis and reporting

## Development

### Project Structure
```
alx-backend-security/
├── alx_backend_security/
│   ├── settings.py          # Django settings
│   ├── urls.py             # Main URL configuration
│   ├── celery.py           # Celery configuration
│   └── __init__.py         # Celery app import
├── ip_tracking/
│   ├── models.py           # RequestLog, BlockedIP, SuspiciousIP
│   ├── middleware.py       # IPTrackingMiddleware
│   ├── views.py            # Rate-limited API views
│   ├── tasks.py            # Celery tasks
│   ├── admin.py            # Admin configuration
│   ├── urls.py             # App URL patterns
│   └── management/
│       └── commands/
│           └── block_ip.py # IP blocking command
├── requirements.txt        # Dependencies
└── README.md              # This file
```

### Testing
```bash
# Test the system
python manage.py shell

# Test middleware
from ip_tracking.models import RequestLog
RequestLog.objects.all()

# Test blocking
python manage.py block_ip 127.0.0.1 --reason "Test"

# Test Celery tasks
from ip_tracking.tasks import detect_suspicious_activity
detect_suspicious_activity.delay()
```

## Production Deployment

### Security Considerations
- Change `SECRET_KEY` in production
- Set `DEBUG = False`
- Configure proper database (PostgreSQL recommended)
- Use Redis for caching and Celery broker
- Set up proper logging and monitoring
- Configure firewall and reverse proxy

### Scaling
- Use Redis for distributed caching
- Deploy Celery workers on separate servers
- Consider database read replicas for analytics
- Implement proper backup strategies

## License

This project is part of the ALX Backend Security curriculum.

## Support

For issues and questions, please refer to the ALX Backend Security documentation or create an issue in the repository.
