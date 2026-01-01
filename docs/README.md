# 城市植被覆盖率计算与可视化系统

## 项目简介

本系统是一个基于遥感影像的城市植被覆盖率分析平台，集成了数据管理、NDVI计算、MAE深度学习模型、交互式地图可视化等功能。

## 技术栈

### 后端
- **框架**: Python + Django + Django REST Framework
- **数据处理**: Pandas, NumPy, Rasterio, GDAL
- **AI模型**: PyTorch (MAE模型)
- **数据存储**: MySQL + Hadoop HDFS

### 前端
- **框架**: Vue 3 + Vite
- **UI组件**: Element Plus
- **地图**: Leaflet.js
- **图表**: Chart.js

## 功能模块

### 1. 用户管理
- 用户注册/登录
- 角色权限控制（管理员、分析员、普通用户、运维人员）
- 用户信息管理

### 2. 数据管理
- 遥感影像上传（支持TIFF、IMG等格式）
- 文件存储到HDFS分布式系统
- 数据导出下载

### 3. 数据清洗
- TIFF归一化处理
- 异常值截断
- 数据质量检查

### 4. NDVI分析
- 计算归一化植被指数
- 植被覆盖率分类统计
- 彩色可视化图生成
- 直方图分析

### 5. MAE模型
- 预训练模型加载
- 图像遮罩与重建
- 质量评估（MSE、PSNR、SSIM）

### 6. 地图可视化
- 基于Leaflet的交互式地图
- 多图层叠加显示
- 区域选择分析
- 地图书签功能

### 7. 报告生成
- 自定义分析报告
- 支持PDF、Word、HTML格式
- 包含图表和统计数据

### 8. 系统监控
- 访问量统计
- 用户角色分布
- 地区访问分析
- 操作日志记录

## 安装部署

### 后端安装

```bash
cd backend
pip install -r requirements.txt

# 配置数据库
# 修改 django_project/settings.py 中的数据库配置

# 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser

# 启动服务
python manage.py runserver 8000
```

### 前端安装

```bash
cd frontend
npm install
npm run dev
```

## 项目结构

```
city-vegetation-coverage/
├── backend/                 # Django后端
│   ├── apps/               # 应用模块
│   │   ├── users/          # 用户管理
│   │   ├── data_manager/   # 数据管理
│   │   ├── vegetation_analysis/  # 植被分析
│   │   ├── model_service/  # 模型服务
│   │   ├── visualization/  # 可视化
│   │   └── system_monitor/ # 系统监控
│   ├── services/           # 业务服务
│   └── django_project/     # 项目配置
├── frontend/               # Vue前端
│   └── src/
│       ├── views/          # 页面组件
│       ├── api/            # API接口
│       ├── store/          # 状态管理
│       └── router/         # 路由配置
├── data_processing/        # 数据处理脚本
├── model/                  # AI模型
│   └── mae/               # MAE模型
└── docs/                   # 文档
```

## 用户角色权限

| 角色 | 权限 |
|------|------|
| 系统管理员 | 全部功能 |
| 数据分析员 | 数据上传、分析、报告生成 |
| 普通用户 | 查看、下载、地图探索 |
| 运维人员 | 系统监控、日志查看 |

## API文档

详见 [api_document.md](api_document.md)

## 许可证

MIT License
