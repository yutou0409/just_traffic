from django.db import models
from django.conf import settings


class MapLayer(models.Model):
    """地图图层"""
    
    LAYER_TYPE_CHOICES = (
        ('base', '底图'),
        ('ndvi', 'NDVI图层'),
        ('vegetation', '植被图层'),
        ('boundary', '边界图层'),
        ('custom', '自定义图层'),
    )
    
    name = models.CharField(max_length=100, verbose_name='图层名称')
    layer_type = models.CharField(max_length=20, choices=LAYER_TYPE_CHOICES, verbose_name='图层类型')
    description = models.TextField(blank=True, null=True, verbose_name='描述')
    
    # 图层配置
    tile_url = models.CharField(max_length=500, blank=True, null=True, verbose_name='瓦片URL')
    geojson_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='GeoJSON路径')
    image_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='图像路径')
    bounds = models.JSONField(blank=True, null=True, verbose_name='边界范围')
    
    # 样式
    style = models.JSONField(default=dict, verbose_name='样式配置')
    opacity = models.FloatField(default=1.0, verbose_name='透明度')
    z_index = models.IntegerField(default=0, verbose_name='层级')
    
    is_visible = models.BooleanField(default=True, verbose_name='默认可见')
    is_public = models.BooleanField(default=True, verbose_name='公开')
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='创建者'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'map_layers'
        verbose_name = '地图图层'
        verbose_name_plural = '地图图层'
        ordering = ['z_index', '-created_at']


class MapBookmark(models.Model):
    """地图书签/视图"""
    
    name = models.CharField(max_length=100, verbose_name='书签名称')
    description = models.TextField(blank=True, null=True, verbose_name='描述')
    
    # 视图配置
    center_lat = models.FloatField(verbose_name='中心纬度')
    center_lng = models.FloatField(verbose_name='中心经度')
    zoom = models.IntegerField(default=10, verbose_name='缩放级别')
    
    # 关联的图层
    layers = models.ManyToManyField(MapLayer, related_name='bookmarks', verbose_name='图层')
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='map_bookmarks',
        verbose_name='用户'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'map_bookmarks'
        verbose_name = '地图书签'
        verbose_name_plural = '地图书签'
        ordering = ['-created_at']


class ChartConfig(models.Model):
    """图表配置"""
    
    CHART_TYPE_CHOICES = (
        ('line', '折线图'),
        ('bar', '柱状图'),
        ('pie', '饼图'),
        ('scatter', '散点图'),
        ('heatmap', '热力图'),
        ('area', '面积图'),
    )
    
    name = models.CharField(max_length=100, verbose_name='图表名称')
    chart_type = models.CharField(max_length=20, choices=CHART_TYPE_CHOICES, verbose_name='图表类型')
    description = models.TextField(blank=True, null=True, verbose_name='描述')
    
    # 数据配置
    data_source = models.CharField(max_length=100, verbose_name='数据来源')
    data_config = models.JSONField(default=dict, verbose_name='数据配置')
    
    # 图表配置
    chart_options = models.JSONField(default=dict, verbose_name='图表选项')
    
    is_public = models.BooleanField(default=True, verbose_name='公开')
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name='创建者'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    class Meta:
        db_table = 'chart_configs'
        verbose_name = '图表配置'
        verbose_name_plural = '图表配置'
        ordering = ['-created_at']
