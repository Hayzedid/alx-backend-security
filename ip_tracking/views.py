from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.contrib.auth import authenticate, login
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django_ratelimit.decorators import ratelimit
from django.contrib.auth.decorators import login_required
from .models import RequestLog, BlockedIP, SuspiciousIP
import json


@ratelimit(key='ip', rate='5/m', method='POST', block=True)
@csrf_exempt
@require_http_methods(["POST"])
def login_view(request):
    """
    Login view with rate limiting.
    Anonymous users: 5 requests/minute
    """
    try:
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return JsonResponse({'error': 'Username and password required'}, status=400)
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return JsonResponse({'message': 'Login successful'}, status=200)
        else:
            return JsonResponse({'error': 'Invalid credentials'}, status=401)
            
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@ratelimit(key='ip', rate='10/m', method='GET', block=True)
@login_required
def dashboard_view(request):
    """
    Dashboard view with rate limiting for authenticated users.
    Authenticated users: 10 requests/minute
    """
    return JsonResponse({
        'message': 'Welcome to the dashboard',
        'user': request.user.username
    })


@ratelimit(key='ip', rate='5/m', method='GET', block=True)
def admin_stats_view(request):
    """
    Admin statistics view with rate limiting.
    Sensitive endpoint with 5 requests/minute limit.
    """
    if not request.user.is_staff:
        return JsonResponse({'error': 'Admin access required'}, status=403)
    
    stats = {
        'total_requests': RequestLog.objects.count(),
        'blocked_ips': BlockedIP.objects.count(),
        'suspicious_ips': SuspiciousIP.objects.filter(is_resolved=False).count(),
        'recent_requests': list(RequestLog.objects.values('ip_address', 'path', 'timestamp')[:10])
    }
    
    return JsonResponse(stats)


def health_check(request):
    """Simple health check endpoint without rate limiting."""
    return HttpResponse("OK", status=200)
