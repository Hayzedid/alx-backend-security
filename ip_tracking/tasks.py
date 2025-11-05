from celery import shared_task
from django.utils import timezone
from django.db.models import Count
from datetime import timedelta
import logging
from .models import RequestLog, SuspiciousIP

logger = logging.getLogger(__name__)


@shared_task
def detect_suspicious_activity():
    """
    Celery task to detect suspicious IP activity.
    Runs hourly to flag IPs with suspicious behavior.
    """
    try:
        # Get the time range for the last hour
        one_hour_ago = timezone.now() - timedelta(hours=1)
        
        # Define sensitive paths
        sensitive_paths = ['/admin', '/login', '/api/auth', '/accounts/login']
        
        # Flag 1: IPs exceeding 100 requests per hour
        high_volume_ips = (
            RequestLog.objects
            .filter(timestamp__gte=one_hour_ago)
            .values('ip_address')
            .annotate(request_count=Count('id'))
            .filter(request_count__gt=100)
        )
        
        flagged_count = 0
        
        for ip_data in high_volume_ips:
            ip_address = ip_data['ip_address']
            request_count = ip_data['request_count']
            
            # Check if already flagged recently (within last 24 hours)
            recent_flag = SuspiciousIP.objects.filter(
                ip_address=ip_address,
                flagged_at__gte=timezone.now() - timedelta(hours=24),
                reason__contains='High volume'
            ).exists()
            
            if not recent_flag:
                SuspiciousIP.objects.create(
                    ip_address=ip_address,
                    reason=f'High volume activity: {request_count} requests in 1 hour'
                )
                flagged_count += 1
                logger.warning(f'Flagged IP {ip_address} for high volume: {request_count} requests')
        
        # Flag 2: IPs accessing sensitive paths frequently
        sensitive_access_ips = (
            RequestLog.objects
            .filter(
                timestamp__gte=one_hour_ago,
                path__in=sensitive_paths
            )
            .values('ip_address')
            .annotate(sensitive_requests=Count('id'))
            .filter(sensitive_requests__gte=5)  # 5 or more sensitive requests
        )
        
        for ip_data in sensitive_access_ips:
            ip_address = ip_data['ip_address']
            sensitive_count = ip_data['sensitive_requests']
            
            # Check if already flagged recently
            recent_flag = SuspiciousIP.objects.filter(
                ip_address=ip_address,
                flagged_at__gte=timezone.now() - timedelta(hours=24),
                reason__contains='Sensitive path access'
            ).exists()
            
            if not recent_flag:
                SuspiciousIP.objects.create(
                    ip_address=ip_address,
                    reason=f'Sensitive path access: {sensitive_count} requests to sensitive endpoints'
                )
                flagged_count += 1
                logger.warning(f'Flagged IP {ip_address} for sensitive access: {sensitive_count} requests')
        
        # Flag 3: IPs with unusual path access patterns (many different paths)
        diverse_path_ips = (
            RequestLog.objects
            .filter(timestamp__gte=one_hour_ago)
            .values('ip_address')
            .annotate(
                unique_paths=Count('path', distinct=True),
                total_requests=Count('id')
            )
            .filter(unique_paths__gte=20, total_requests__gte=30)  # 20+ unique paths, 30+ requests
        )
        
        for ip_data in diverse_path_ips:
            ip_address = ip_data['ip_address']
            unique_paths = ip_data['unique_paths']
            total_requests = ip_data['total_requests']
            
            # Check if already flagged recently
            recent_flag = SuspiciousIP.objects.filter(
                ip_address=ip_address,
                flagged_at__gte=timezone.now() - timedelta(hours=24),
                reason__contains='Path scanning'
            ).exists()
            
            if not recent_flag:
                SuspiciousIP.objects.create(
                    ip_address=ip_address,
                    reason=f'Path scanning behavior: {unique_paths} unique paths in {total_requests} requests'
                )
                flagged_count += 1
                logger.warning(f'Flagged IP {ip_address} for path scanning: {unique_paths} unique paths')
        
        logger.info(f'Anomaly detection completed. Flagged {flagged_count} suspicious IPs.')
        return f'Flagged {flagged_count} suspicious IPs'
        
    except Exception as e:
        logger.error(f'Error in anomaly detection task: {e}')
        raise


@shared_task
def cleanup_old_logs():
    """
    Celery task to clean up old request logs.
    Removes logs older than 30 days to prevent database bloat.
    """
    try:
        thirty_days_ago = timezone.now() - timedelta(days=30)
        
        deleted_count, _ = RequestLog.objects.filter(timestamp__lt=thirty_days_ago).delete()
        
        logger.info(f'Cleaned up {deleted_count} old request logs')
        return f'Cleaned up {deleted_count} old request logs'
        
    except Exception as e:
        logger.error(f'Error in cleanup task: {e}')
        raise


@shared_task
def generate_security_report():
    """
    Generate a daily security report with statistics.
    """
    try:
        # Get statistics for the last 24 hours
        twenty_four_hours_ago = timezone.now() - timedelta(hours=24)
        
        stats = {
            'total_requests_24h': RequestLog.objects.filter(timestamp__gte=twenty_four_hours_ago).count(),
            'unique_ips_24h': RequestLog.objects.filter(timestamp__gte=twenty_four_hours_ago).values('ip_address').distinct().count(),
            'suspicious_ips_flagged': SuspiciousIP.objects.filter(flagged_at__gte=twenty_four_hours_ago).count(),
            'top_requesting_ips': list(
                RequestLog.objects
                .filter(timestamp__gte=twenty_four_hours_ago)
                .values('ip_address')
                .annotate(request_count=Count('id'))
                .order_by('-request_count')[:10]
            )
        }
        
        logger.info(f'Security report generated: {stats}')
        return stats
        
    except Exception as e:
        logger.error(f'Error generating security report: {e}')
        raise
