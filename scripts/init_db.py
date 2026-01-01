"""
数据库初始化脚本
"""
import os
import sys
import django

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.model_service.models import MAEModel

User = get_user_model()


def create_superuser():
    """创建超级管理员"""
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123',
            role='admin'
        )
        print("Created superuser: admin / admin123")
    else:
        print("Superuser already exists")


def create_test_users():
    """创建测试用户"""
    users = [
        {'username': 'analyst', 'email': 'analyst@example.com', 'password': 'analyst123', 'role': 'analyst'},
        {'username': 'user', 'email': 'user@example.com', 'password': 'user123', 'role': 'user'},
        {'username': 'operator', 'email': 'operator@example.com', 'password': 'operator123', 'role': 'operator'},
    ]
    
    for user_data in users:
        if not User.objects.filter(username=user_data['username']).exists():
            User.objects.create_user(**user_data)
            print(f"Created user: {user_data['username']} / {user_data['password']}")
        else:
            print(f"User {user_data['username']} already exists")


def create_default_mae_model():
    """创建默认MAE模型配置"""
    if not MAEModel.objects.exists():
        MAEModel.objects.create(
            name='MAE ViT-Base',
            version='1.0.0',
            description='预训练的MAE Vision Transformer模型',
            model_path='model/mae/weights/mae_pretrain_vit_base.pth',
            input_size=224,
            patch_size=16,
            mask_ratio=0.75,
            is_active=True
        )
        print("Created default MAE model configuration")
    else:
        print("MAE model configuration already exists")


if __name__ == '__main__':
    print("Initializing database...")
    create_superuser()
    create_test_users()
    create_default_mae_model()
    print("Database initialization complete!")
