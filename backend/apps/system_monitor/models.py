from django.db import models
from django.conf import settings


class AccessLog(models.Model):
    """访问日志"""
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='access_logs',
        verbose_name='用户'
    )
    
    # 请求信息
    path = models.CharField(max_length=500, verbose_name='请求路径')
    method = models.CharField(max_length=10, verbose_name='请求方法')
    query_params = models.TextField(blank=True, null=True, verbose_name='查询参数')
    
    # 客户端信息
    ip_address = models.GenericIPAddressField(verbose_name='IP地址')
    user_agent = models.TextField(blank=True, null=True, verbose_name='用户代理')
    referer = models.CharField(max_length=500, blank=True, null=True, verbose_name='来源')
    
    # 地理位置
    country = models.CharField(max_length=50, blank=True, null=True, verbose_name='国家')
    region = models.CharField(max_length=100, blank=True, null=True, verbose_name='地区')
    city = models.CharField(max_length=100, blank=True, null=True, verbose_name='城市')
    
    # 响应信息
    status_code = models.IntegerField(verbose_name='状态码')
    response_time = models.FloatField(verbose_name='响应时间(ms)')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='访问时间')
    
    class Meta:
        db_table = 'access_logs'
        verbose_name = '访问日志'
        verbose_name_plural = '访问日志'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['ip_address']),
            models.Index(fields=['user']),
        ]


class SystemMetric(models.Model):
    """系统指标"""
    
    METRIC_TYPE_CHOICES = (
        ('cpu', 'CPU使用率'),
        ('memory', '内存使用率'),
        ('disk', '磁盘使用率'),
        ('network', '网络流量'),
        ('request', '请求数'),
    )
    
    metric_type = models.CharField(max_length=20, choices=METRIC_TYPE_CHOICES, verbose_name='指标类型')
    value = models.FloatField(verbose_name='值')
    unit = models.CharField(max_length=20, verbose_name='单位')
    metadata = models.JSONField(default=dict, verbose_name='元数据')
    
    recorded_at = models.DateTimeField(auto_now_add=True, verbose_name='记录时间')
    
    class Meta:
        db_table = 'system_metrics'
        verbose_name = '系统指标'
        verbose_name_plural = '系统指标'
        ordering = ['-recorded_at']


class ErrorLog(models.Model):
    """错误日志"""
    
    LEVEL_CHOICES = (
        ('debug', 'DEBUG'),
        ('info', 'INFO'),
        ('warning', 'WARNING'),
        ('error', 'ERROR'),
        ('critical', 'CRITICAL'),
    )
    
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, verbose_name='级别')
    message = models.TextField(verbose_name='消息')
    traceback = models.TextField(blank=True, null=True, verbose_name='堆栈跟踪')
    
    # 关联信息
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='用户'
    )
    path = models.CharField(max_length=500, blank=True, null=True, verbose_name='请求路径')
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name='IP地址')
    
    is_resolved = models.BooleanField(default=False, verbose_name='已解决')
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='resolved_errors',
        verbose_name='解决者'
    )
    resolved_at = models.DateTimeField(blank=True, null=True, verbose_name='解决时间')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'error_logs'
        verbose_name = '错误日志'
        verbose_name_plural = '错误日志'
        ordering = ['-created_at']


class OperationLog(models.Model):
    """操作日志"""
    
    ACTION_CHOICES = (
        ('create', '创建'),
        ('update', '更新'),
        ('delete', '删除'),
        ('upload', '上传'),
        ('download', '下载'),
        ('analyze', '分析'),
        ('export', '导出'),
        ('login', '登录'),
        ('logout', '登出'),
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='operation_logs',
        verbose_name='用户'
    )
    
    action = models.CharField(max_length=20, choices=ACTION_CHOICES, verbose_name='操作类型')
    resource_type = models.CharField(max_length=50, verbose_name='资源类型')
    resource_id = models.CharField(max_length=50, blank=True, null=True, verbose_name='资源ID')
    description = models.TextField(verbose_name='描述')
    
    ip_address = models.GenericIPAddressField(verbose_name='IP地址')
    user_agent = models.TextField(blank=True, null=True, verbose_name='用户代理')
    
    old_value = models.JSONField(blank=True, null=True, verbose_name='旧值')
    new_value = models.JSONField(blank=True, null=True, verbose_name='新值')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='操作时间')
    
    class Meta:
        db_table = 'operation_logs'
        verbose_name = '操作日志'
        verbose_name_plural = '操作日志'
        ordering = ['-created_at']
