from rest_framework import serializers
from .models import AccessLog, SystemMetric, ErrorLog, OperationLog


class AccessLogSerializer(serializers.ModelSerializer):
    """访问日志序列化器"""
    
    username = serializers.CharField(source='user.username', read_only=True, allow_null=True)
    
    class Meta:
        model = AccessLog
        fields = (
            'id', 'user', 'username', 'path', 'method', 'query_params',
            'ip_address', 'user_agent', 'referer',
            'country', 'region', 'city',
            'status_code', 'response_time', 'created_at'
        )


class SystemMetricSerializer(serializers.ModelSerializer):
    """系统指标序列化器"""
    
    metric_type_display = serializers.CharField(source='get_metric_type_display', read_only=True)
    
    class Meta:
        model = SystemMetric
        fields = (
            'id', 'metric_type', 'metric_type_display',
            'value', 'unit', 'metadata', 'recorded_at'
        )


class ErrorLogSerializer(serializers.ModelSerializer):
    """错误日志序列化器"""
    
    level_display = serializers.CharField(source='get_level_display', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True, allow_null=True)
    
    class Meta:
        model = ErrorLog
        fields = (
            'id', 'level', 'level_display', 'message', 'traceback',
            'user', 'username', 'path', 'ip_address',
            'is_resolved', 'resolved_by', 'resolved_at', 'created_at'
        )


class OperationLogSerializer(serializers.ModelSerializer):
    """操作日志序列化器"""
    
    action_display = serializers.CharField(source='get_action_display', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True, allow_null=True)
    
    class Meta:
        model = OperationLog
        fields = (
            'id', 'user', 'username', 'action', 'action_display',
            'resource_type', 'resource_id', 'description',
            'ip_address', 'user_agent', 'old_value', 'new_value', 'created_at'
        )


class DashboardStatsSerializer(serializers.Serializer):
    """仪表盘统计序列化器"""
    
    total_visits = serializers.IntegerField()
    today_visits = serializers.IntegerField()
    active_users = serializers.IntegerField()
    total_users = serializers.IntegerField()
    error_count = serializers.IntegerField()
    avg_response_time = serializers.FloatField()


class VisitTrendSerializer(serializers.Serializer):
    """访问趋势序列化器"""
    
    date = serializers.DateField()
    count = serializers.IntegerField()


class RegionStatsSerializer(serializers.Serializer):
    """地区统计序列化器"""
    
    region = serializers.CharField()
    count = serializers.IntegerField()
    percentage = serializers.FloatField()


class RoleStatsSerializer(serializers.Serializer):
    """角色统计序列化器"""
    
    role = serializers.CharField()
    role_display = serializers.CharField()
    count = serializers.IntegerField()
    percentage = serializers.FloatField()
