"""
自定义权限类
"""
from rest_framework import permissions


class IsAdminUser(permissions.BasePermission):
    """仅管理员可访问"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'


class IsAnalystUser(permissions.BasePermission):
    """分析员及以上可访问"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and \
               request.user.role in ['admin', 'analyst']


class IsOperatorUser(permissions.BasePermission):
    """运维人员及管理员可访问"""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and \
               request.user.role in ['admin', 'operator']


class RoleBasedPermission(permissions.BasePermission):
    """基于角色的权限控制"""
    
    allowed_roles = []
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        allowed = getattr(view, 'allowed_roles', self.allowed_roles)
        return request.user.role in allowed or request.user.role == 'admin'
