import time
import logging
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class AccessLogMiddleware(MiddlewareMixin):
    """访问日志中间件"""
    
    def process_request(self, request):
        request.start_time = time.time()
    
    def process_response(self, request, response):
        # 跳过静态文件和健康检查
        skip_paths = ['/static/', '/media/', '/health/', '/favicon.ico']
        if any(request.path.startswith(p) for p in skip_paths):
            return response
        
        try:
            from .models import AccessLog
            
            # 计算响应时间
            response_time = 0
            if hasattr(request, 'start_time'):
                response_time = (time.time() - request.start_time) * 1000  # 转换为毫秒
            
            # 获取客户端IP
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip_address = x_forwarded_for.split(',')[0].strip()
            else:
                ip_address = request.META.get('REMOTE_ADDR', '0.0.0.0')
            
            # 创建访问日志
            AccessLog.objects.create(
                user=request.user if request.user.is_authenticated else None,
                path=request.path,
                method=request.method,
                query_params=request.GET.urlencode() if request.GET else None,
                ip_address=ip_address,
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                referer=request.META.get('HTTP_REFERER'),
                status_code=response.status_code,
                response_time=response_time,
            )
        except Exception as e:
            logger.error(f"Failed to log access: {e}")
        
        return response
