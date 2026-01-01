from django.db import models
from django.conf import settings
from apps.data_manager.models import DataFile


class MAEModel(models.Model):
    """MAE模型版本管理"""
    
    name = models.CharField(max_length=100, verbose_name='模型名称')
    version = models.CharField(max_length=50, verbose_name='版本号')
    description = models.TextField(blank=True, null=True, verbose_name='描述')
    model_path = models.CharField(max_length=500, verbose_name='模型路径')
    
    # 模型配置
    input_size = models.IntegerField(default=224, verbose_name='输入尺寸')
    patch_size = models.IntegerField(default=16, verbose_name='Patch尺寸')
    mask_ratio = models.FloatField(default=0.75, verbose_name='遮罩比例')
    
    is_active = models.BooleanField(default=False, verbose_name='是否激活')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'mae_models'
        verbose_name = 'MAE模型'
        verbose_name_plural = 'MAE模型'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} v{self.version}"


class MAEInferenceResult(models.Model):
    """MAE推理结果"""
    
    STATUS_CHOICES = (
        ('pending', '等待中'),
        ('processing', '处理中'),
        ('completed', '已完成'),
        ('failed', '失败'),
    )
    
    source_file = models.ForeignKey(
        DataFile,
        on_delete=models.CASCADE,
        related_name='mae_results',
        verbose_name='源文件'
    )
    model = models.ForeignKey(
        MAEModel,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='使用模型'
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    
    # 输入输出
    mask_ratio = models.FloatField(default=0.75, verbose_name='遮罩比例')
    original_image_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='原始图像')
    masked_image_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='遮罩图像')
    reconstructed_image_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='重建图像')
    comparison_image_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='对比图像')
    
    # 质量评估
    mse = models.FloatField(blank=True, null=True, verbose_name='MSE')
    psnr = models.FloatField(blank=True, null=True, verbose_name='PSNR')
    ssim = models.FloatField(blank=True, null=True, verbose_name='SSIM')
    
    error_message = models.TextField(blank=True, null=True, verbose_name='错误信息')
    processing_time = models.FloatField(blank=True, null=True, verbose_name='处理时间(秒)')
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='创建者'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'mae_inference_results'
        verbose_name = 'MAE推理结果'
        verbose_name_plural = 'MAE推理结果'
        ordering = ['-created_at']
