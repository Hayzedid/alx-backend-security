import logging
import requests
from django.http import HttpResponseForbidden
from django.utils.deprecation import MiddlewareMixin
from django.core.cache import cache
from django.conf import settings
from .models import RequestLog, BlockedIP

logger = logging.getLogger(__name__)


class IPTrackingMiddleware(MiddlewareMixin):
    """
    Middleware to log IP addresses and block requests from blacklisted IPs.
    """
    
    def get_client_ip(self, request):
        """Extract the real client IP address from the request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def is_ip_blocked(self, ip_address):
        """Check if IP is blocked using cache for performance."""
        cache_key = f"blocked_ip_{ip_address}"
        is_blocked = cache.get(cache_key)
        
        if is_blocked is None:
            # Check database and cache result for 1 hour
            is_blocked = BlockedIP.objects.filter(ip_address=ip_address).exists()
            cache.set(cache_key, is_blocked, 3600)
        
        return is_blocked
    
    def process_request(self, request):
        """Process incoming request for IP blocking."""
        ip_address = self.get_client_ip(request)
        
        # Check if IP is blocked
        if self.is_ip_blocked(ip_address):
            logger.warning(f"Blocked request from IP: {ip_address} to {request.path}")
            return HttpResponseForbidden("Access denied. Your IP address has been blocked.")
        
        return None
    
    def get_geolocation(self, ip_address):
        """Get geolocation data for IP address with caching."""
        # Skip geolocation for private/local IPs
        if ip_address in ['127.0.0.1', 'localhost'] or ip_address.startswith('192.168.') or ip_address.startswith('10.'):
            return None, None
        
        cache_key = f"geolocation_{ip_address}"
        cached_data = cache.get(cache_key)
        
        if cached_data is not None:
            return cached_data.get('country'), cached_data.get('city')
        
        try:
            # Using a free geolocation API (ip-api.com)
            response = requests.get(
                f"http://ip-api.com/json/{ip_address}",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    country = data.get('country')
                    city = data.get('city')
                    
                    # Cache for 24 hours
                    cache.set(cache_key, {'country': country, 'city': city}, 86400)
                    return country, city
        
        except Exception as e:
            logger.warning(f"Geolocation lookup failed for {ip_address}: {e}")
        
        # Cache negative result for 1 hour to avoid repeated failed lookups
        cache.set(cache_key, {'country': None, 'city': None}, 3600)
        return None, None
    
    def process_response(self, request, response):
        """Log request details after processing."""
        try:
            ip_address = self.get_client_ip(request)
            path = request.path
            
            # Get geolocation data
            country, city = self.get_geolocation(ip_address)
            
            # Log the request
            RequestLog.objects.create(
                ip_address=ip_address,
                path=path,
                country=country,
                city=city
            )
            
            location_info = f" from {country}, {city}" if country else ""
            logger.info(f"Request logged: {ip_address}{location_info} -> {path}")
            
        except Exception as e:
            logger.error(f"Error logging request: {e}")
        
        return response
