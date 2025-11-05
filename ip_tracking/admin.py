from django.contrib import admin
from .models import RequestLog, BlockedIP, SuspiciousIP


@admin.register(RequestLog)
class RequestLogAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'path', 'country', 'city', 'timestamp']
    list_filter = ['timestamp', 'country', 'city']
    search_fields = ['ip_address', 'path', 'country', 'city']
    readonly_fields = ['timestamp']
    ordering = ['-timestamp']
    list_per_page = 50


@admin.register(BlockedIP)
class BlockedIPAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'reason', 'created_at']
    list_filter = ['created_at']
    search_fields = ['ip_address', 'reason']
    readonly_fields = ['created_at']
    ordering = ['-created_at']


@admin.register(SuspiciousIP)
class SuspiciousIPAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'reason', 'flagged_at', 'is_resolved']
    list_filter = ['flagged_at', 'is_resolved']
    search_fields = ['ip_address', 'reason']
    readonly_fields = ['flagged_at']
    ordering = ['-flagged_at']
    actions = ['mark_as_resolved']
    
    def mark_as_resolved(self, request, queryset):
        queryset.update(is_resolved=True)
        self.message_user(request, f"{queryset.count()} suspicious IPs marked as resolved.")
    mark_as_resolved.short_description = "Mark selected suspicious IPs as resolved"
