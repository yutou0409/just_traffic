from rest_framework import status, generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from .models import UserLoginLog
from .serializers import (
    UserRegisterSerializer, UserLoginSerializer, UserSerializer,
    UserUpdateSerializer, ChangePasswordSerializer, UserLoginLogSerializer,
    AdminUserSerializer
)

User = get_user_model()


def get_client_ip(request):
    """获取客户端IP地址"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


class UserRegisterView(generics.CreateAPIView):
    """用户注册"""
    
    queryset = User.objects.all()
    permission_classes = (permissions.AllowAny,)
    serializer_class = UserRegisterSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # 生成JWT令牌
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'code': 200,
            'message': '注册成功',
            'data': {
                'user': UserSerializer(user).data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }
        }, status=status.HTTP_201_CREATED)


class UserLoginView(APIView):
    """用户登录"""
    
    permission_classes = (permissions.AllowAny,)
    
    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        
        ip = get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # 更新用户登录信息
            user.login_count += 1
            user.last_login_ip = ip
            user.save(update_fields=['login_count', 'last_login_ip'])
            
            # 记录登录日志
            UserLoginLog.objects.create(
                user=user,
                ip_address=ip,
                user_agent=user_agent,
                is_success=True
            )
            
            # 生成JWT令牌
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'code': 200,
                'message': '登录成功',
                'data': {
                    'user': UserSerializer(user).data,
                    'tokens': {
                        'refresh': str(refresh),
                        'access': str(refresh.access_token),
                    }
                }
            })
        
        # 登录失败记录
        username = request.data.get('username')
        if username:
            try:
                user = User.objects.get(username=username)
                UserLoginLog.objects.create(
                    user=user,
                    ip_address=ip,
                    user_agent=user_agent,
                    is_success=False
                )
            except User.DoesNotExist:
                pass
        
        return Response({
            'code': 400,
            'message': '登录失败',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class UserLogoutView(APIView):
    """用户登出"""
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({
                'code': 200,
                'message': '登出成功'
            })
        except Exception as e:
            return Response({
                'code': 200,
                'message': '登出成功'
            })


class UserProfileView(APIView):
    """获取当前用户信息"""
    
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response({
            'code': 200,
            'data': serializer.data
        })
    
    def put(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'code': 200,
                'message': '更新成功',
                'data': UserSerializer(request.user).data
            })
        return Response({
            'code': 400,
            'message': '更新失败',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """修改密码"""
    
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            if not user.check_password(serializer.validated_data['old_password']):
                return Response({
                    'code': 400,
                    'message': '原密码错误'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            return Response({
                'code': 200,
                'message': '密码修改成功'
            })
        
        return Response({
            'code': 400,
            'message': '密码修改失败',
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class AdminUserListView(generics.ListCreateAPIView):
    """管理员-用户列表"""
    
    queryset = User.objects.all()
    serializer_class = AdminUserSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        role = self.request.query_params.get('role')
        is_active = self.request.query_params.get('is_active')
        search = self.request.query_params.get('search')
        
        if role:
            queryset = queryset.filter(role=role)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        if search:
            queryset = queryset.filter(username__icontains=search)
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        # 检查权限
        if request.user.role != 'admin':
            return Response({
                'code': 403,
                'message': '无权限访问'
            }, status=status.HTTP_403_FORBIDDEN)
        
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class AdminUserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """管理员-用户详情"""
    
    queryset = User.objects.all()
    serializer_class = AdminUserSerializer
    
    def retrieve(self, request, *args, **kwargs):
        if request.user.role != 'admin':
            return Response({
                'code': 403,
                'message': '无权限访问'
            }, status=status.HTTP_403_FORBIDDEN)
        
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'code': 200,
            'data': serializer.data
        })
    
    def update(self, request, *args, **kwargs):
        if request.user.role != 'admin':
            return Response({
                'code': 403,
                'message': '无权限访问'
            }, status=status.HTTP_403_FORBIDDEN)
        
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'code': 200,
            'message': '更新成功',
            'data': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        if request.user.role != 'admin':
            return Response({
                'code': 403,
                'message': '无权限访问'
            }, status=status.HTTP_403_FORBIDDEN)
        
        instance = self.get_object()
        instance.is_active = False  # 软删除
        instance.save()
        
        return Response({
            'code': 200,
            'message': '用户已禁用'
        })


class UserLoginLogListView(generics.ListAPIView):
    """登录日志列表"""
    
    serializer_class = UserLoginLogSerializer
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return UserLoginLog.objects.all()
        return UserLoginLog.objects.filter(user=self.request.user)
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })
