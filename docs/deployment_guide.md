# 部署指南

## 环境要求

### 后端环境
- Python 3.9+
- MySQL 5.7+ 或 8.0
- Hadoop HDFS (可选)

### 前端环境
- Node.js 16+
- npm 或 yarn

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd city-vegetation-coverage
```

### 2. 运行安装脚本

Windows:
```bash
scripts\setup.bat
```

### 3. 配置数据库

编辑 `backend/django_project/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'vegetation_db',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

创建数据库:
```sql
CREATE DATABASE vegetation_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. 启动服务

后端:
```bash
cd backend
python manage.py runserver 8000
```

前端:
```bash
cd frontend
npm run dev
```

### 5. 访问系统

- 前端: http://localhost:3000
- 后端API: http://localhost:8000/api
- 管理后台: http://localhost:8000/admin

## 生产环境部署

### 使用 Gunicorn + Nginx

1. 安装 Gunicorn:
```bash
pip install gunicorn
```

2. 启动 Gunicorn:
```bash
gunicorn django_project.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

3. Nginx 配置:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /static/ {
        alias /path/to/backend/staticfiles/;
    }

    location /media/ {
        alias /path/to/backend/media/;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }
}
```

### 前端构建

```bash
cd frontend
npm run build
```

生成的静态文件在 `dist/` 目录下。

## HDFS 配置

如果需要使用 HDFS 存储:

1. 安装并配置 Hadoop
2. 修改 `backend/django_project/settings.py`:

```python
HDFS_CONFIG = {
    'url': 'http://your-namenode:9870',
    'user': 'hadoop',
    'root_path': '/vegetation_data'
}
```

## 常见问题

### 1. 数据库连接失败
- 检查 MySQL 服务是否启动
- 确认数据库用户名和密码正确
- 确保数据库已创建

### 2. 静态文件404
```bash
python manage.py collectstatic
```

### 3. CORS 错误
检查 `settings.py` 中的 CORS 配置:
```python
CORS_ALLOW_ALL_ORIGINS = True  # 开发环境
```

### 4. 上传文件大小限制
修改 Nginx 配置:
```nginx
client_max_body_size 500M;
```
