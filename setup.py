#!/usr/bin/env python
"""
Setup script for ALX Backend Security IP Tracking System
Automates the initial setup process.
"""

import os
import sys
import subprocess
import django
from django.core.management import execute_from_command_line


def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        if isinstance(command, list):
            result = subprocess.run(command, check=True, capture_output=True, text=True)
        else:
            result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stdout:
            print(f"   Output: {e.stdout}")
        if e.stderr:
            print(f"   Error: {e.stderr}")
        return False


def setup_django():
    """Setup Django project."""
    print("🚀 Setting up ALX Backend Security IP Tracking System...")
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'alx_backend_security.settings')
    
    # Install requirements
    if not run_command([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      "Installing Python dependencies"):
        return False
    
    # Setup Django
    django.setup()
    
    # Make migrations
    if not run_command([sys.executable, 'manage.py', 'makemigrations'], 
                      "Creating database migrations"):
        return False
    
    # Apply migrations
    if not run_command([sys.executable, 'manage.py', 'migrate'], 
                      "Applying database migrations"):
        return False
    
    # Collect static files
    if not run_command([sys.executable, 'manage.py', 'collectstatic', '--noinput'], 
                      "Collecting static files"):
        print("⚠️ Static files collection failed (this is normal for development)")
    
    return True


def create_superuser():
    """Create a superuser for admin access."""
    print("👤 Creating superuser...")
    try:
        from django.contrib.auth.models import User
        
        # Check if superuser already exists
        if User.objects.filter(is_superuser=True).exists():
            print("✅ Superuser already exists!")
            return True
        
        # Create superuser
        User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        print("✅ Superuser created successfully!")
        print("   Username: admin")
        print("   Password: admin123")
        print("   ⚠️ Please change the password in production!")
        return True
        
    except Exception as e:
        print(f"❌ Failed to create superuser: {e}")
        return False


def setup_sample_data():
    """Create some sample data for testing."""
    print("📊 Setting up sample data...")
    try:
        from ip_tracking.models import RequestLog, BlockedIP
        
        # Create sample request logs
        sample_ips = [
            ('192.168.1.100', '/api/login/', 'United States', 'New York'),
            ('10.0.0.50', '/admin/', 'Canada', 'Toronto'),
            ('172.16.0.25', '/api/dashboard/', 'United Kingdom', 'London'),
        ]
        
        for ip, path, country, city in sample_ips:
            RequestLog.objects.get_or_create(
                ip_address=ip,
                path=path,
                defaults={'country': country, 'city': city}
            )
        
        # Create sample blocked IP
        BlockedIP.objects.get_or_create(
            ip_address='192.168.1.999',
            defaults={'reason': 'Sample blocked IP for testing'}
        )
        
        print("✅ Sample data created successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Failed to create sample data: {e}")
        return False


def check_redis():
    """Check if Redis is available."""
    print("🔍 Checking Redis availability...")
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis is running and accessible!")
        return True
    except Exception as e:
        print(f"⚠️ Redis not available: {e}")
        print("   Celery tasks will not work without Redis.")
        print("   Install Redis and start the server for full functionality.")
        return False


def display_next_steps():
    """Display next steps for the user."""
    print("\n🎉 Setup completed successfully!")
    print("=" * 50)
    print("Next steps:")
    print("1. Start the Django development server:")
    print("   python manage.py runserver")
    print()
    print("2. Access the admin interface:")
    print("   http://127.0.0.1:8000/admin/")
    print("   Username: admin")
    print("   Password: admin123")
    print()
    print("3. Test API endpoints:")
    print("   POST http://127.0.0.1:8000/api/login/")
    print("   GET  http://127.0.0.1:8000/api/dashboard/")
    print("   GET  http://127.0.0.1:8000/api/health/")
    print()
    print("4. Start Celery worker (optional, requires Redis):")
    print("   celery -A alx_backend_security worker --loglevel=info")
    print()
    print("5. Start Celery beat (optional, requires Redis):")
    print("   celery -A alx_backend_security beat --loglevel=info")
    print()
    print("6. Run tests:")
    print("   python test_security_system.py")
    print()
    print("7. Block/unblock IPs:")
    print("   python manage.py block_ip 192.168.1.100 --reason 'Test'")
    print("   python manage.py block_ip 192.168.1.100 --unblock")


def main():
    """Main setup function."""
    print("🚀 ALX Backend Security - Setup Script")
    print("=" * 40)
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    success = True
    
    # Setup Django
    if not setup_django():
        success = False
    
    # Create superuser
    if success and not create_superuser():
        success = False
    
    # Setup sample data
    if success and not setup_sample_data():
        success = False
    
    # Check Redis
    check_redis()
    
    if success:
        display_next_steps()
    else:
        print("\n❌ Setup failed. Please check the errors above and try again.")
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
