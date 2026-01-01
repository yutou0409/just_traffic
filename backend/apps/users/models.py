from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """自定义用户模型"""
    
    ROLE_CHOICES = (
        ('admin', '系统管理员'),
        ('analyst', '数据分析员'),
        ('user', '普通用户'),
        ('operator', '运维人员'),
    )
    
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='user',
        verbose_name='用户角色'
    )
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='电话号码')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name='头像')
    department = models.CharField(max_length=100, blank=True, null=True, verbose_name='部门')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    last_login_ip = models.GenericIPAddressField(blank=True, null=True, verbose_name='最后登录IP')
    login_count = models.IntegerField(default=0, verbose_name='登录次数')
    
    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = '用户'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def has_permission(self, permission_code):
        """检查用户是否有特定权限"""
        role_permissions = {
            'admin': ['all'],
            'analyst': ['upload', 'analyze', 'report', 'visualize'],
            'user': ['view', 'download', 'explore'],
            'operator': ['monitor', 'backup', 'logs'],
        }
        user_perms = role_permissions.get(self.role, [])
        return 'all' in user_perms or permission_code in user_perms


class UserLoginLog(models.Model):
    """用户登录日志"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_logs')
    ip_address = models.GenericIPAddressField(verbose_name='IP地址')
    user_agent = models.TextField(blank=True, null=True, verbose_name='用户代理')
    login_time = models.DateTimeField(auto_now_add=True, verbose_name='登录时间')
    location = models.CharField(max_length=200, blank=True, null=True, verbose_name='登录地区')
    is_success = models.BooleanField(default=True, verbose_name='是否成功')
    
    class Meta:
        db_table = 'user_login_logs'
        verbose_name = '登录日志'
        verbose_name_plural = '登录日志'
        ordering = ['-login_time']
