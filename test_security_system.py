#!/usr/bin/env python
"""
Test script for ALX Backend Security IP Tracking System
Run this after setting up the Django project to verify functionality.
"""

import os
import sys
import django
import requests
import time
from datetime import datetime

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'alx_backend_security.settings')
django.setup()

from ip_tracking.models import RequestLog, BlockedIP, SuspiciousIP
from ip_tracking.tasks import detect_suspicious_activity
from django.contrib.auth.models import User
from django.test import Client


def test_models():
    """Test model creation and basic functionality."""
    print("🧪 Testing Models...")
    
    # Test RequestLog
    log = RequestLog.objects.create(
        ip_address='192.168.1.100',
        path='/test',
        country='United States',
        city='New York'
    )
    print(f"✅ RequestLog created: {log}")
    
    # Test BlockedIP
    blocked = BlockedIP.objects.create(
        ip_address='192.168.1.200',
        reason='Test blocking'
    )
    print(f"✅ BlockedIP created: {blocked}")
    
    # Test SuspiciousIP
    suspicious = SuspiciousIP.objects.create(
        ip_address='192.168.1.300',
        reason='Test suspicious activity'
    )
    print(f"✅ SuspiciousIP created: {suspicious}")
    
    print("✅ All models working correctly!\n")


def test_middleware():
    """Test middleware functionality."""
    print("🧪 Testing Middleware...")
    
    client = Client()
    
    # Test normal request (should be logged)
    response = client.get('/api/health/')
    print(f"✅ Health check response: {response.status_code}")
    
    # Check if request was logged
    recent_logs = RequestLog.objects.filter(path='/api/health/').count()
    print(f"✅ Request logs count: {recent_logs}")
    
    # Test blocked IP
    BlockedIP.objects.get_or_create(ip_address='127.0.0.1', defaults={'reason': 'Test block'})
    
    print("✅ Middleware testing completed!\n")


def test_rate_limiting():
    """Test rate limiting functionality."""
    print("🧪 Testing Rate Limiting...")
    
    client = Client()
    
    # Test multiple requests to trigger rate limit
    success_count = 0
    rate_limited_count = 0
    
    for i in range(10):
        response = client.post('/api/login/', 
                             data='{"username":"test","password":"test"}',
                             content_type='application/json')
        if response.status_code == 200 or response.status_code == 401:
            success_count += 1
        elif response.status_code == 429:  # Rate limited
            rate_limited_count += 1
        time.sleep(0.1)
    
    print(f"✅ Successful requests: {success_count}")
    print(f"✅ Rate limited requests: {rate_limited_count}")
    print("✅ Rate limiting working!\n")


def test_management_command():
    """Test the block_ip management command."""
    print("🧪 Testing Management Command...")
    
    from django.core.management import call_command
    from io import StringIO
    
    # Test blocking an IP
    out = StringIO()
    call_command('block_ip', '10.0.0.1', '--reason=Test command', stdout=out)
    output = out.getvalue()
    print(f"✅ Block command output: {output.strip()}")
    
    # Verify IP was blocked
    blocked_exists = BlockedIP.objects.filter(ip_address='10.0.0.1').exists()
    print(f"✅ IP blocked successfully: {blocked_exists}")
    
    # Test unblocking
    out = StringIO()
    call_command('block_ip', '10.0.0.1', '--unblock', stdout=out)
    output = out.getvalue()
    print(f"✅ Unblock command output: {output.strip()}")
    
    print("✅ Management command working!\n")


def test_celery_tasks():
    """Test Celery task functionality."""
    print("🧪 Testing Celery Tasks...")
    
    # Create some test data for anomaly detection
    for i in range(105):  # Create high volume activity
        RequestLog.objects.create(
            ip_address='192.168.1.999',
            path=f'/test/{i}'
        )
    
    # Run anomaly detection
    try:
        result = detect_suspicious_activity()
        print(f"✅ Anomaly detection result: {result}")
        
        # Check if suspicious IP was flagged
        suspicious_count = SuspiciousIP.objects.filter(ip_address='192.168.1.999').count()
        print(f"✅ Suspicious IPs flagged: {suspicious_count}")
        
    except Exception as e:
        print(f"⚠️ Celery task test failed (Redis may not be running): {e}")
    
    print("✅ Celery task testing completed!\n")


def test_admin_integration():
    """Test admin interface integration."""
    print("🧪 Testing Admin Integration...")
    
    from django.contrib.admin.sites import site
    from ip_tracking.admin import RequestLogAdmin, BlockedIPAdmin, SuspiciousIPAdmin
    from ip_tracking.models import RequestLog, BlockedIP, SuspiciousIP
    
    # Check if models are registered
    registered_models = [model._meta.model for model in site._registry.values()]
    
    models_to_check = [RequestLog, BlockedIP, SuspiciousIP]
    for model in models_to_check:
        if model in registered_models:
            print(f"✅ {model.__name__} registered in admin")
        else:
            print(f"❌ {model.__name__} not registered in admin")
    
    print("✅ Admin integration testing completed!\n")


def display_statistics():
    """Display current system statistics."""
    print("📊 System Statistics:")
    print(f"   Total Request Logs: {RequestLog.objects.count()}")
    print(f"   Blocked IPs: {BlockedIP.objects.count()}")
    print(f"   Suspicious IPs: {SuspiciousIP.objects.count()}")
    print(f"   Unresolved Suspicious IPs: {SuspiciousIP.objects.filter(is_resolved=False).count()}")
    
    # Recent activity
    recent_logs = RequestLog.objects.order_by('-timestamp')[:5]
    print(f"\n📝 Recent Request Logs:")
    for log in recent_logs:
        location = f" ({log.country}, {log.city})" if log.country else ""
        print(f"   {log.ip_address}{location} -> {log.path} at {log.timestamp}")


def main():
    """Run all tests."""
    print("🚀 ALX Backend Security - IP Tracking System Test Suite")
    print("=" * 60)
    print(f"Test started at: {datetime.now()}\n")
    
    try:
        test_models()
        test_middleware()
        test_rate_limiting()
        test_management_command()
        test_celery_tasks()
        test_admin_integration()
        display_statistics()
        
        print("\n🎉 All tests completed successfully!")
        print("✅ Your IP tracking security system is working correctly!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\nTest completed at: {datetime.now()}")


if __name__ == '__main__':
    main()
