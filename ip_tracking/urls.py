from django.urls import path
from . import views

app_name = 'ip_tracking'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('admin-stats/', views.admin_stats_view, name='admin_stats'),
    path('health/', views.health_check, name='health_check'),
]
