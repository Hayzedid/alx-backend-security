from django.core.management.base import BaseCommand, CommandError
from django.core.cache import cache
from ip_tracking.models import BlockedIP
import ipaddress


class Command(BaseCommand):
    help = 'Block or unblock IP addresses'

    def add_arguments(self, parser):
        parser.add_argument(
            'ip_address',
            type=str,
            help='IP address to block or unblock'
        )
        parser.add_argument(
            '--reason',
            type=str,
            default='Manual block',
            help='Reason for blocking the IP address'
        )
        parser.add_argument(
            '--unblock',
            action='store_true',
            help='Unblock the specified IP address'
        )

    def handle(self, *args, **options):
        ip_address = options['ip_address']
        reason = options['reason']
        unblock = options['unblock']

        # Validate IP address
        try:
            ipaddress.ip_address(ip_address)
        except ValueError:
            raise CommandError(f'Invalid IP address: {ip_address}')

        if unblock:
            # Unblock IP
            try:
                blocked_ip = BlockedIP.objects.get(ip_address=ip_address)
                blocked_ip.delete()
                
                # Clear cache
                cache_key = f"blocked_ip_{ip_address}"
                cache.delete(cache_key)
                
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully unblocked IP: {ip_address}')
                )
            except BlockedIP.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'IP address {ip_address} is not currently blocked')
                )
        else:
            # Block IP
            blocked_ip, created = BlockedIP.objects.get_or_create(
                ip_address=ip_address,
                defaults={'reason': reason}
            )
            
            if created:
                # Clear cache to force refresh
                cache_key = f"blocked_ip_{ip_address}"
                cache.delete(cache_key)
                
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully blocked IP: {ip_address} (Reason: {reason})')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'IP address {ip_address} is already blocked')
                )
