from rest_framework import serializers
from .models import MapLayer, MapBookmark, ChartConfig


class MapLayerSerializer(serializers.ModelSerializer):
    """地图图层序列化器"""
    
    layer_type_display = serializers.CharField(source='get_layer_type_display', read_only=True)
    
    class Meta:
        model = MapLayer
        fields = (
            'id', 'name', 'layer_type', 'layer_type_display', 'description',
            'tile_url', 'geojson_path', 'image_path', 'bounds',
            'style', 'opacity', 'z_index', 'is_visible', 'is_public',
            'created_by', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')


class MapBookmarkSerializer(serializers.ModelSerializer):
    """地图书签序列化器"""
    
    layers = MapLayerSerializer(many=True, read_only=True)
    layer_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = MapBookmark
        fields = (
            'id', 'name', 'description',
            'center_lat', 'center_lng', 'zoom',
            'layers', 'layer_ids', 'user', 'created_at'
        )
        read_only_fields = ('id', 'user', 'created_at')
    
    def create(self, validated_data):
        layer_ids = validated_data.pop('layer_ids', [])
        bookmark = super().create(validated_data)
        if layer_ids:
            bookmark.layers.set(MapLayer.objects.filter(id__in=layer_ids))
        return bookmark


class ChartConfigSerializer(serializers.ModelSerializer):
    """图表配置序列化器"""
    
    chart_type_display = serializers.CharField(source='get_chart_type_display', read_only=True)
    
    class Meta:
        model = ChartConfig
        fields = (
            'id', 'name', 'chart_type', 'chart_type_display', 'description',
            'data_source', 'data_config', 'chart_options',
            'is_public', 'created_by', 'created_at'
        )
        read_only_fields = ('id', 'created_by', 'created_at')


class VegetationStatsSerializer(serializers.Serializer):
    """植被统计数据序列化器"""
    
    total_area = serializers.FloatField()
    vegetation_area = serializers.FloatField()
    vegetation_ratio = serializers.FloatField()
    ndvi_mean = serializers.FloatField()
    ndvi_std = serializers.FloatField()
    classification = serializers.DictField()
    time_series = serializers.ListField(required=False)
