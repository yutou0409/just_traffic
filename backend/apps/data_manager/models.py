from django.db import models
from django.conf import settings
import os


class DataFile(models.Model):
    """数据文件模型"""
    
    FILE_TYPE_CHOICES = (
        ('tif', 'TIFF影像'),
        ('tiff', 'TIFF影像'),
        ('img', 'IMG影像'),
        ('geojson', 'GeoJSON'),
        ('shp', 'Shapefile'),
        ('other', '其他'),
    )
    
    STATUS_CHOICES = (
        ('pending', '待处理'),
        ('processing', '处理中'),
        ('completed', '已完成'),
        ('failed', '处理失败'),
    )
    
    name = models.CharField(max_length=255, verbose_name='文件名')
    original_name = models.CharField(max_length=255, verbose_name='原始文件名')
    file_type = models.CharField(max_length=20, choices=FILE_TYPE_CHOICES, verbose_name='文件类型')
    file_size = models.BigIntegerField(verbose_name='文件大小(字节)')
    local_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='本地路径')
    hdfs_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='HDFS路径')
    
    # 元数据
    width = models.IntegerField(blank=True, null=True, verbose_name='宽度(像素)')
    height = models.IntegerField(blank=True, null=True, verbose_name='高度(像素)')
    bands = models.IntegerField(blank=True, null=True, verbose_name='波段数')
    crs = models.CharField(max_length=100, blank=True, null=True, verbose_name='坐标系')
    bounds = models.JSONField(blank=True, null=True, verbose_name='边界范围')
    
    # 状态信息
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    is_cleaned = models.BooleanField(default=False, verbose_name='是否已清洗')
    is_normalized = models.BooleanField(default=False, verbose_name='是否已归一化')
    
    # 关联信息
    uploader = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='uploaded_files',
        verbose_name='上传者'
    )
    description = models.TextField(blank=True, null=True, verbose_name='描述')
    tags = models.JSONField(default=list, verbose_name='标签')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'data_files'
        verbose_name = '数据文件'
        verbose_name_plural = '数据文件'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name
    
    @property
    def file_size_display(self):
        """格式化文件大小显示"""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.2f} {unit}"
            size /= 1024
        return f"{size:.2f} TB"


class ProcessingTask(models.Model):
    """数据处理任务"""
    
    TASK_TYPE_CHOICES = (
        ('normalize', '归一化'),
        ('clean', '数据清洗'),
        ('ndvi', 'NDVI计算'),
        ('mae', 'MAE推理'),
        ('export', '数据导出'),
    )
    
    STATUS_CHOICES = (
        ('pending', '等待中'),
        ('running', '运行中'),
        ('completed', '已完成'),
        ('failed', '失败'),
    )
    
    data_file = models.ForeignKey(DataFile, on_delete=models.CASCADE, related_name='tasks')
    task_type = models.CharField(max_length=20, choices=TASK_TYPE_CHOICES, verbose_name='任务类型')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    progress = models.IntegerField(default=0, verbose_name='进度(%)')
    result = models.JSONField(blank=True, null=True, verbose_name='结果')
    error_message = models.TextField(blank=True, null=True, verbose_name='错误信息')
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='创建者'
    )
    started_at = models.DateTimeField(blank=True, null=True, verbose_name='开始时间')
    completed_at = models.DateTimeField(blank=True, null=True, verbose_name='完成时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'processing_tasks'
        verbose_name = '处理任务'
        verbose_name_plural = '处理任务'
        ordering = ['-created_at']


class DataExport(models.Model):
    """数据导出记录"""
    
    STATUS_CHOICES = (
        ('pending', '准备中'),
        ('processing', '打包中'),
        ('ready', '可下载'),
        ('expired', '已过期'),
    )
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='exports')
    files = models.ManyToManyField(DataFile, related_name='exports')
    file_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='导出文件路径')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    download_count = models.IntegerField(default=0, verbose_name='下载次数')
    expires_at = models.DateTimeField(blank=True, null=True, verbose_name='过期时间')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'data_exports'
        verbose_name = '数据导出'
        verbose_name_plural = '数据导出'
        ordering = ['-created_at']
