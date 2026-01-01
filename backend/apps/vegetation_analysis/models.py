from django.db import models
from django.conf import settings
from apps.data_manager.models import DataFile


class NDVIResult(models.Model):
    """NDVI计算结果"""
    
    source_file = models.ForeignKey(
        DataFile, 
        on_delete=models.CASCADE, 
        related_name='ndvi_results',
        verbose_name='源文件'
    )
    result_file = models.ForeignKey(
        DataFile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ndvi_source',
        verbose_name='结果文件'
    )
    
    # NDVI统计数据
    min_value = models.FloatField(verbose_name='最小值')
    max_value = models.FloatField(verbose_name='最大值')
    mean_value = models.FloatField(verbose_name='平均值')
    std_value = models.FloatField(verbose_name='标准差')
    
    # 植被覆盖率统计
    vegetation_ratio = models.FloatField(verbose_name='植被覆盖率(%)')
    high_vegetation_ratio = models.FloatField(default=0, verbose_name='高植被覆盖率(%)')
    medium_vegetation_ratio = models.FloatField(default=0, verbose_name='中植被覆盖率(%)')
    low_vegetation_ratio = models.FloatField(default=0, verbose_name='低植被覆盖率(%)')
    non_vegetation_ratio = models.FloatField(default=0, verbose_name='非植被覆盖率(%)')
    
    # 处理信息
    red_band = models.IntegerField(default=3, verbose_name='红色波段索引')
    nir_band = models.IntegerField(default=4, verbose_name='近红外波段索引')
    
    # 结果图像路径
    ndvi_image_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='NDVI图像路径')
    colormap_image_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='彩色图路径')
    histogram_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='直方图路径')
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='创建者'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'ndvi_results'
        verbose_name = 'NDVI结果'
        verbose_name_plural = 'NDVI结果'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"NDVI-{self.source_file.name}"


class VegetationAnalysis(models.Model):
    """植被分析记录"""
    
    ANALYSIS_TYPE_CHOICES = (
        ('single', '单时相分析'),
        ('multi', '多时相对比'),
        ('change', '变化检测'),
    )
    
    name = models.CharField(max_length=200, verbose_name='分析名称')
    analysis_type = models.CharField(max_length=20, choices=ANALYSIS_TYPE_CHOICES, verbose_name='分析类型')
    description = models.TextField(blank=True, null=True, verbose_name='描述')
    
    # 分析区域
    bounds = models.JSONField(blank=True, null=True, verbose_name='分析边界')
    area_name = models.CharField(max_length=100, blank=True, null=True, verbose_name='区域名称')
    
    # 分析结果
    results = models.JSONField(default=dict, verbose_name='分析结果')
    summary = models.TextField(blank=True, null=True, verbose_name='分析摘要')
    
    # 关联的NDVI结果
    ndvi_results = models.ManyToManyField(NDVIResult, related_name='analyses', verbose_name='NDVI结果')
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='创建者'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'vegetation_analyses'
        verbose_name = '植被分析'
        verbose_name_plural = '植被分析'
        ordering = ['-created_at']


class AnalysisReport(models.Model):
    """分析报告"""
    
    FORMAT_CHOICES = (
        ('pdf', 'PDF'),
        ('docx', 'Word'),
        ('html', 'HTML'),
    )
    
    STATUS_CHOICES = (
        ('generating', '生成中'),
        ('ready', '已完成'),
        ('failed', '失败'),
    )
    
    title = models.CharField(max_length=200, verbose_name='报告标题')
    analysis = models.ForeignKey(
        VegetationAnalysis,
        on_delete=models.CASCADE,
        related_name='reports',
        verbose_name='关联分析'
    )
    format = models.CharField(max_length=10, choices=FORMAT_CHOICES, default='pdf', verbose_name='格式')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='generating', verbose_name='状态')
    file_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='文件路径')
    
    # 报告内容配置
    include_charts = models.BooleanField(default=True, verbose_name='包含图表')
    include_maps = models.BooleanField(default=True, verbose_name='包含地图')
    include_statistics = models.BooleanField(default=True, verbose_name='包含统计')
    custom_content = models.TextField(blank=True, null=True, verbose_name='自定义内容')
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='创建者'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'analysis_reports'
        verbose_name = '分析报告'
        verbose_name_plural = '分析报告'
        ordering = ['-created_at']
