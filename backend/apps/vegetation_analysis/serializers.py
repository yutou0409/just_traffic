from rest_framework import serializers
from .models import NDVIResult, VegetationAnalysis, AnalysisReport


class NDVIResultSerializer(serializers.ModelSerializer):
    """NDVI结果序列化器"""
    
    source_file_name = serializers.CharField(source='source_file.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = NDVIResult
        fields = (
            'id', 'source_file', 'source_file_name', 'result_file',
            'min_value', 'max_value', 'mean_value', 'std_value',
            'vegetation_ratio', 'high_vegetation_ratio', 'medium_vegetation_ratio',
            'low_vegetation_ratio', 'non_vegetation_ratio',
            'red_band', 'nir_band',
            'ndvi_image_path', 'colormap_image_path', 'histogram_path',
            'created_by', 'created_by_name', 'created_at'
        )
        read_only_fields = (
            'id', 'result_file', 'min_value', 'max_value', 'mean_value', 'std_value',
            'vegetation_ratio', 'high_vegetation_ratio', 'medium_vegetation_ratio',
            'low_vegetation_ratio', 'non_vegetation_ratio',
            'ndvi_image_path', 'colormap_image_path', 'histogram_path',
            'created_by', 'created_at'
        )


class NDVICalculateSerializer(serializers.Serializer):
    """NDVI计算请求序列化器"""
    
    file_id = serializers.IntegerField(help_text='源文件ID')
    red_band = serializers.IntegerField(default=3, help_text='红色波段索引(从0开始)')
    nir_band = serializers.IntegerField(default=4, help_text='近红外波段索引(从0开始)')


class VegetationAnalysisSerializer(serializers.ModelSerializer):
    """植被分析序列化器"""
    
    analysis_type_display = serializers.CharField(source='get_analysis_type_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    ndvi_count = serializers.SerializerMethodField()
    
    class Meta:
        model = VegetationAnalysis
        fields = (
            'id', 'name', 'analysis_type', 'analysis_type_display',
            'description', 'bounds', 'area_name', 'results', 'summary',
            'ndvi_results', 'ndvi_count',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'results', 'summary', 'created_by', 'created_at', 'updated_at')
    
    def get_ndvi_count(self, obj):
        return obj.ndvi_results.count()


class AnalysisReportSerializer(serializers.ModelSerializer):
    """分析报告序列化器"""
    
    format_display = serializers.CharField(source='get_format_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    analysis_name = serializers.CharField(source='analysis.name', read_only=True)
    
    class Meta:
        model = AnalysisReport
        fields = (
            'id', 'title', 'analysis', 'analysis_name',
            'format', 'format_display', 'status', 'status_display',
            'file_path', 'include_charts', 'include_maps', 'include_statistics',
            'custom_content', 'created_by', 'created_at'
        )
        read_only_fields = ('id', 'status', 'file_path', 'created_by', 'created_at')


class GenerateReportSerializer(serializers.Serializer):
    """生成报告请求序列化器"""
    
    analysis_id = serializers.IntegerField(help_text='分析ID')
    title = serializers.CharField(max_length=200, help_text='报告标题')
    format = serializers.ChoiceField(choices=['pdf', 'docx', 'html'], default='pdf')
    include_charts = serializers.BooleanField(default=True)
    include_maps = serializers.BooleanField(default=True)
    include_statistics = serializers.BooleanField(default=True)
    custom_content = serializers.CharField(required=False, allow_blank=True)


class RegionAnalysisSerializer(serializers.Serializer):
    """区域分析请求序列化器"""
    
    ndvi_result_id = serializers.IntegerField(help_text='NDVI结果ID')
    bounds = serializers.DictField(help_text='区域边界 {minLat, maxLat, minLng, maxLng}')
    area_name = serializers.CharField(required=False, allow_blank=True)
