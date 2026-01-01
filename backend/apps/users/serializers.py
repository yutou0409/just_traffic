from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, UserLoginLog


class UserRegisterSerializer(serializers.ModelSerializer):
    """用户注册序列化器"""
    
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password2', 'phone', 'department')
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "两次密码不一致"})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
            phone=validated_data.get('phone'),
            department=validated_data.get('department'),
            role='user'  # 默认为普通用户
        )
        return user


class UserLoginSerializer(serializers.Serializer):
    """用户登录序列化器"""
    
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if not user:
                raise serializers.ValidationError('用户名或密码错误')
            if not user.is_active:
                raise serializers.ValidationError('该账户已被禁用')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('请输入用户名和密码')
        
        return attrs


class UserSerializer(serializers.ModelSerializer):
    """用户信息序列化器"""
    
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'phone', 'avatar', 
            'department', 'role', 'role_display', 'is_active',
            'created_at', 'updated_at', 'last_login', 'login_count'
        )
        read_only_fields = ('id', 'created_at', 'updated_at', 'last_login', 'login_count')


class UserUpdateSerializer(serializers.ModelSerializer):
    """用户信息更新序列化器"""
    
    class Meta:
        model = User
        fields = ('email', 'phone', 'avatar', 'department')


class ChangePasswordSerializer(serializers.Serializer):
    """修改密码序列化器"""
    
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password2 = serializers.CharField(required=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({"new_password": "两次新密码不一致"})
        return attrs


class UserLoginLogSerializer(serializers.ModelSerializer):
    """登录日志序列化器"""
    
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = UserLoginLog
        fields = ('id', 'username', 'ip_address', 'user_agent', 'login_time', 'location', 'is_success')


class AdminUserSerializer(serializers.ModelSerializer):
    """管理员用户管理序列化器"""
    
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'phone', 'avatar', 
            'department', 'role', 'role_display', 'is_active',
            'is_staff', 'created_at', 'updated_at', 'last_login', 'login_count'
        )
        read_only_fields = ('id', 'created_at', 'updated_at', 'last_login', 'login_count')
