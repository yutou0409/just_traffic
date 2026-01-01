# API接口文档

## 基础信息

- **Base URL**: `http://localhost:8000/api`
- **认证方式**: JWT Bearer Token
- **响应格式**: JSON

## 认证接口

### 用户注册
```
POST /users/register/
```

**请求参数**:
```json
{
  "username": "string",
  "email": "string",
  "password": "string",
  "password2": "string",
  "phone": "string"
}
```

### 用户登录
```
POST /users/login/
```

**请求参数**:
```json
{
  "username": "string",
  "password": "string"
}
```

**响应**:
```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "user": {...},
    "tokens": {
      "access": "string",
      "refresh": "string"
    }
  }
}
```

## 数据管理接口

### 获取文件列表
```
GET /data/files/
```

### 上传文件
```
POST /data/files/upload/
Content-Type: multipart/form-data
```

### 导出数据
```
POST /data/exports/create/
```

**请求参数**:
```json
{
  "file_ids": [1, 2, 3]
}
```

## NDVI分析接口

### 计算NDVI
```
POST /vegetation/ndvi/calculate/
```

**请求参数**:
```json
{
  "file_id": 1,
  "red_band": 3,
  "nir_band": 4
}
```

**响应**:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "vegetation_ratio": 65.5,
    "mean_value": 0.42,
    "std_value": 0.15,
    "high_vegetation_ratio": 25.3,
    "medium_vegetation_ratio": 22.1,
    "low_vegetation_ratio": 18.1,
    "non_vegetation_ratio": 34.5
  }
}
```

### 区域分析
```
POST /vegetation/analysis/region/
```

**请求参数**:
```json
{
  "ndvi_result_id": 1,
  "bounds": {
    "minLat": 39.8,
    "maxLat": 40.0,
    "minLng": 116.2,
    "maxLng": 116.5
  }
}
```

## MAE模型接口

### 执行推理
```
POST /model/mae/inference/
```

**请求参数**:
```json
{
  "file_id": 1,
  "mask_ratio": 0.75
}
```

**响应**:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "mse": 150.5,
    "psnr": 28.5,
    "ssim": 0.85,
    "processing_time": 2.5
  }
}
```

## 可视化接口

### 获取图层列表
```
GET /visualization/layers/
```

### 获取统计数据
```
GET /visualization/stats/
```

### 获取图表数据
```
GET /visualization/chart-data/?type=pie|line|bar
```

## 报告接口

### 生成报告
```
POST /vegetation/reports/generate/
```

**请求参数**:
```json
{
  "analysis_id": 1,
  "title": "植被分析报告",
  "format": "pdf",
  "include_charts": true,
  "include_maps": true,
  "include_statistics": true,
  "custom_content": ""
}
```

### 下载报告
```
GET /vegetation/reports/{id}/download/
```

## 系统监控接口

### 获取仪表盘数据
```
GET /monitor/dashboard/
```

### 获取访问趋势
```
GET /monitor/visit-trend/?days=7
```

### 获取访问日志
```
GET /monitor/access-logs/
```

## 错误码

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未授权 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |
