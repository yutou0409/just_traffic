from datetime import timedelta
from django.utils import timezone
from django.db.models import Count, Avg, F
from django.db.models.functions import TruncDate, TruncHour
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import AccessLog, SystemMetric, ErrorLog, OperationLog
from .serializers import (
    AccessLogSerializer, SystemMetricSerializer,
    ErrorLogSerializer, OperationLogSerializer
)
from apps.users.models import User


class DashboardStatsView(APIView):
    """仪表盘统计数据"""
    
    def get(self, request):
        # 检查权限
        if request.user.role not in ['admin', 'operator']:
            return Response({
                'code': 403,
                'message': '无权限访问'
            }, status=status.HTTP_403_FORBIDDEN)
        
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_ago = now - timedelta(days=7)
        
        # 统计数据
        total_visits = AccessLog.objects.count()
        today_visits = AccessLog.objects.filter(created_at__gte=today_start).count()
        active_users = AccessLog.objects.filter(
            created_at__gte=week_ago,
            user__isnull=False
        ).values('user').distinct().count()
        total_users = User.objects.filter(is_active=True).count()
        error_count = ErrorLog.objects.filter(
            created_at__gte=week_ago,
            is_resolved=False
        ).count()
        avg_response_time = AccessLog.objects.filter(
            created_at__gte=today_start
        ).aggregate(avg=Avg('response_time'))['avg'] or 0
        
        return Response({
            'code': 200,
            'data': {
                'total_visits': total_visits,
                'today_visits': today_visits,
                'active_users': active_users,
                'total_users': total_users,
                'error_count': error_count,
                'avg_response_time': round(avg_response_time, 2)
            }
        })


class VisitTrendView(APIView):
    """访问趋势"""
    
    def get(self, request):
        if request.user.role not in ['admin', 'operator']:
            return Response({
                'code': 403,
                'message': '无权限访问'
            }, status=status.HTTP_403_FORBIDDEN)
        
        days = int(request.query_params.get('days', 7))
        start_date = timezone.now() - timedelta(days=days)
        
        # 按天统计访问量
        daily_stats = AccessLog.objects.filter(
            created_at__gte=start_date
        ).annotate(
            date=TruncDate('created_at')
        ).values('date').annotate(
            count=Count('id')
        ).order_by('date')
        
        return Response({
            'code': 200,
            'data': list(daily_stats)
        })


class HourlyTrendView(APIView):
    """小时访问趋势"""
    
    def get(self, request):
        if request.user.role not in ['admin', 'operator']:
            return Response({
                'code': 403,
                'message': '无权限访问'
            }, status=status.HTTP_403_FORBIDDEN)
        
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # 按小时统计
        hourly_stats = AccessLog.objects.filter(
            created_at__gte=today_start
        ).annotate(
            hour=TruncHour('created_at')
        ).values('hour').annotate(
            count=Count('id')
        ).order_by('hour')
        
        return Response({
            'code': 200,
            'data': list(hourly_stats)
        })


class RegionStatsView(APIView):
    """地区统计"""
    
    def get(self, request):
        if request.user.role not in ['admin', 'operator']:
            return Response({
                'code': 403,
                'message': '无权限访问'
            }, status=status.HTTP_403_FORBIDDEN)
        
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        
        # 按地区统计
        total = AccessLog.objects.filter(created_at__gte=start_date).count()
        
        region_stats = AccessLog.objects.filter(
            created_at__gte=start_date,
            region__isnull=False
        ).values('region').annotate(
            count=Count('id')
        ).order_by('-count')[:10]
        
        # 添加百分比
        result = []
        for item in region_stats:
            item['percentage'] = round(item['count'] / total * 100, 2) if total > 0 else 0
            result.append(item)
        
        return Response({
            'code': 200,
            'data': result
        })


class RoleStatsView(APIView):
    """用户角色统计"""
    
    def get(self, request):
        if request.user.role not in ['admin', 'operator']:
            return Response({
                'code': 403,
                'message': '无权限访问'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 用户角色分布
        role_choices = dict(User.ROLE_CHOICES)
        total = User.objects.filter(is_active=True).count()
        
        role_stats = User.objects.filter(
            is_active=True
        ).values('role').annotate(
            count=Count('id')
        ).order_by('-count')
        
        result = []
        for item in role_stats:
            result.append({
                'role': item['role'],
                'role_display': role_choices.get(item['role'], item['role']),
                'count': item['count'],
                'percentage': round(item['count'] / total * 100, 2) if total > 0 else 0
            })
        
        return Response({
            'code': 200,
            'data': result
        })


class AccessLogListView(generics.ListAPIView):
    """访问日志列表"""
    
    serializer_class = AccessLogSerializer
    
    def get_queryset(self):
        if self.request.user.role not in ['admin', 'operator']:
            return AccessLog.objects.none()
        
        queryset = AccessLog.objects.all()
        
        # 过滤参数
        user_id = self.request.query_params.get('user_id')
        path = self.request.query_params.get('path')
        status_code = self.request.query_params.get('status_code')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if path:
            queryset = queryset.filter(path__icontains=path)
        if status_code:
            queryset = queryset.filter(status_code=status_code)
        if start_date:
            queryset = queryset.filter(created_at__gte=start_date)
        if end_date:
            queryset = queryset.filter(created_at__lte=end_date)
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class ErrorLogListView(generics.ListAPIView):
    """错误日志列表"""
    
    serializer_class = ErrorLogSerializer
    
    def get_queryset(self):
        if self.request.user.role not in ['admin', 'operator']:
            return ErrorLog.objects.none()
        
        queryset = ErrorLog.objects.all()
        
        level = self.request.query_params.get('level')
        is_resolved = self.request.query_params.get('is_resolved')
        
        if level:
            queryset = queryset.filter(level=level)
        if is_resolved is not None:
            queryset = queryset.filter(is_resolved=is_resolved.lower() == 'true')
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class ErrorLogResolveView(APIView):
    """解决错误"""
    
    def post(self, request, pk):
        if request.user.role not in ['admin', 'operator']:
            return Response({
                'code': 403,
                'message': '无权限'
            }, status=status.HTTP_403_FORBIDDEN)
        
        try:
            error = ErrorLog.objects.get(pk=pk)
        except ErrorLog.DoesNotExist:
            return Response({
                'code': 404,
                'message': '错误日志不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        error.is_resolved = True
        error.resolved_by = request.user
        error.resolved_at = timezone.now()
        error.save()
        
        return Response({
            'code': 200,
            'message': '已标记为已解决'
        })


class OperationLogListView(generics.ListAPIView):
    """操作日志列表"""
    
    serializer_class = OperationLogSerializer
    
    def get_queryset(self):
        if self.request.user.role not in ['admin', 'operator']:
            return OperationLog.objects.none()
        
        queryset = OperationLog.objects.all()
        
        action = self.request.query_params.get('action')
        user_id = self.request.query_params.get('user_id')
        resource_type = self.request.query_params.get('resource_type')
        
        if action:
            queryset = queryset.filter(action=action)
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if resource_type:
            queryset = queryset.filter(resource_type=resource_type)
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class SystemMetricListView(generics.ListAPIView):
    """系统指标列表"""
    
    serializer_class = SystemMetricSerializer
    
    def get_queryset(self):
        if self.request.user.role not in ['admin', 'operator']:
            return SystemMetric.objects.none()
        
        queryset = SystemMetric.objects.all()
        
        metric_type = self.request.query_params.get('type')
        hours = self.request.query_params.get('hours', 24)
        
        if metric_type:
            queryset = queryset.filter(metric_type=metric_type)
        
        start_time = timezone.now() - timedelta(hours=int(hours))
        queryset = queryset.filter(recorded_at__gte=start_time)
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class SystemHealthView(APIView):
    """系统健康检查"""
    
    def get(self, request):
        from django.db import connection
        
        health_status = {
            'status': 'healthy',
            'database': 'ok',
            'timestamp': timezone.now().isoformat()
        }
        
        # 检查数据库连接
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception as e:
            health_status['status'] = 'unhealthy'
            health_status['database'] = str(e)
        
        return Response({
            'code': 200,
            'data': health_status
        })
