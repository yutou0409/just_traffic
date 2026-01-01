from django.urls import path
from .views import (
    DashboardStatsView, VisitTrendView, HourlyTrendView,
    RegionStatsView, RoleStatsView,
    AccessLogListView, ErrorLogListView, ErrorLogResolveView,
    OperationLogListView, SystemMetricListView, SystemHealthView
)

urlpatterns = [
    # 仪表盘
    path('dashboard/', DashboardStatsView.as_view(), name='dashboard-stats'),
    path('visit-trend/', VisitTrendView.as_view(), name='visit-trend'),
    path('hourly-trend/', HourlyTrendView.as_view(), name='hourly-trend'),
    path('region-stats/', RegionStatsView.as_view(), name='region-stats'),
    path('role-stats/', RoleStatsView.as_view(), name='role-stats'),
    
    # 日志
    path('access-logs/', AccessLogListView.as_view(), name='access-log-list'),
    path('error-logs/', ErrorLogListView.as_view(), name='error-log-list'),
    path('error-logs/<int:pk>/resolve/', ErrorLogResolveView.as_view(), name='error-log-resolve'),
    path('operation-logs/', OperationLogListView.as_view(), name='operation-log-list'),
    
    # 系统指标
    path('metrics/', SystemMetricListView.as_view(), name='metric-list'),
    path('health/', SystemHealthView.as_view(), name='system-health'),
]
