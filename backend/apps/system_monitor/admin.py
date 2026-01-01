from django.contrib import admin
from .models import AccessLog, SystemMetric, ErrorLog, OperationLog


@admin.register(AccessLog)
class AccessLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'path', 'method', 'status_code', 'response_time', 'ip_address', 'created_at')
    list_filter = ('method', 'status_code', 'created_at')
    search_fields = ('path', 'ip_address', 'user__username')
    ordering = ('-created_at',)
    readonly_fields = ('user', 'path', 'method', 'query_params', 'ip_address', 
                       'user_agent', 'referer', 'status_code', 'response_time', 'created_at')


@admin.register(SystemMetric)
class SystemMetricAdmin(admin.ModelAdmin):
    list_display = ('id', 'metric_type', 'value', 'unit', 'recorded_at')
    list_filter = ('metric_type', 'recorded_at')
    ordering = ('-recorded_at',)


@admin.register(ErrorLog)
class ErrorLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'level', 'message', 'user', 'path', 'is_resolved', 'created_at')
    list_filter = ('level', 'is_resolved', 'created_at')
    search_fields = ('message', 'path')
    ordering = ('-created_at',)


@admin.register(OperationLog)
class OperationLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'action', 'resource_type', 'description', 'created_at')
    list_filter = ('action', 'resource_type', 'created_at')
    search_fields = ('description', 'user__username')
    ordering = ('-created_at',)
