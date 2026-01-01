import os
import json
from django.conf import settings
from django.http import FileResponse, Http404
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import MapLayer, MapBookmark, ChartConfig
from .serializers import (
    MapLayerSerializer, MapBookmarkSerializer, 
    ChartConfigSerializer, VegetationStatsSerializer
)
from apps.vegetation_analysis.models import NDVIResult, VegetationAnalysis


class MapLayerListView(generics.ListCreateAPIView):
    """地图图层列表"""
    
    serializer_class = MapLayerSerializer
    
    def get_queryset(self):
        queryset = MapLayer.objects.all()
        if self.request.user.role not in ['admin', 'analyst']:
            queryset = queryset.filter(is_public=True)
        
        layer_type = self.request.query_params.get('type')
        if layer_type:
            queryset = queryset.filter(layer_type=layer_type)
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })
    
    def create(self, request, *args, **kwargs):
        if request.user.role not in ['admin', 'analyst']:
            return Response({
                'code': 403,
                'message': '无权限'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(created_by=request.user)
        
        return Response({
            'code': 200,
            'message': '创建成功',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)


class MapLayerDetailView(generics.RetrieveUpdateDestroyAPIView):
    """地图图层详情"""
    
    queryset = MapLayer.objects.all()
    serializer_class = MapLayerSerializer
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'code': 200,
            'data': serializer.data
        })


class MapBookmarkListView(generics.ListCreateAPIView):
    """地图书签列表"""
    
    serializer_class = MapBookmarkSerializer
    
    def get_queryset(self):
        return MapBookmark.objects.filter(user=self.request.user)
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        
        return Response({
            'code': 200,
            'message': '书签保存成功',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)


class MapBookmarkDetailView(generics.RetrieveDestroyAPIView):
    """地图书签详情"""
    
    serializer_class = MapBookmarkSerializer
    
    def get_queryset(self):
        return MapBookmark.objects.filter(user=self.request.user)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'code': 200,
            'data': serializer.data
        })


class ChartConfigListView(generics.ListCreateAPIView):
    """图表配置列表"""
    
    serializer_class = ChartConfigSerializer
    
    def get_queryset(self):
        queryset = ChartConfig.objects.all()
        if self.request.user.role not in ['admin', 'analyst']:
            queryset = queryset.filter(is_public=True)
        
        chart_type = self.request.query_params.get('type')
        if chart_type:
            queryset = queryset.filter(chart_type=chart_type)
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class VegetationStatsView(APIView):
    """植被统计数据"""
    
    def get(self, request):
        # 获取最新的NDVI结果统计
        ndvi_results = NDVIResult.objects.all().order_by('-created_at')[:10]
        
        if not ndvi_results:
            return Response({
                'code': 200,
                'data': {
                    'total_area': 0,
                    'vegetation_area': 0,
                    'vegetation_ratio': 0,
                    'ndvi_mean': 0,
                    'ndvi_std': 0,
                    'classification': {},
                    'time_series': []
                }
            })
        
        # 计算统计数据
        latest = ndvi_results[0]
        
        stats = {
            'total_area': 100,  # 示例数据
            'vegetation_area': latest.vegetation_ratio,
            'vegetation_ratio': latest.vegetation_ratio,
            'ndvi_mean': latest.mean_value,
            'ndvi_std': latest.std_value,
            'classification': {
                'high_vegetation': latest.high_vegetation_ratio,
                'medium_vegetation': latest.medium_vegetation_ratio,
                'low_vegetation': latest.low_vegetation_ratio,
                'non_vegetation': latest.non_vegetation_ratio,
            },
            'time_series': [
                {
                    'date': r.created_at.strftime('%Y-%m-%d'),
                    'vegetation_ratio': r.vegetation_ratio,
                    'mean_ndvi': r.mean_value
                }
                for r in reversed(list(ndvi_results))
            ]
        }
        
        return Response({
            'code': 200,
            'data': stats
        })


class VegetationChartDataView(APIView):
    """植被图表数据"""
    
    def get(self, request):
        chart_type = request.query_params.get('type', 'pie')
        
        ndvi_results = NDVIResult.objects.all().order_by('-created_at')
        
        if chart_type == 'pie':
            # 植被分类饼图数据
            if ndvi_results:
                latest = ndvi_results[0]
                data = {
                    'labels': ['高植被覆盖', '中植被覆盖', '低植被覆盖', '非植被区域'],
                    'datasets': [{
                        'data': [
                            latest.high_vegetation_ratio,
                            latest.medium_vegetation_ratio,
                            latest.low_vegetation_ratio,
                            latest.non_vegetation_ratio
                        ],
                        'backgroundColor': ['#2E7D32', '#66BB6A', '#C5E1A5', '#FFAB91']
                    }]
                }
            else:
                data = {'labels': [], 'datasets': []}
        
        elif chart_type == 'line':
            # 时间序列折线图数据
            results = list(ndvi_results[:30])
            data = {
                'labels': [r.created_at.strftime('%Y-%m-%d') for r in reversed(results)],
                'datasets': [{
                    'label': '植被覆盖率',
                    'data': [r.vegetation_ratio for r in reversed(results)],
                    'borderColor': '#4CAF50',
                    'fill': False
                }]
            }
        
        elif chart_type == 'bar':
            # NDVI分布柱状图
            if ndvi_results:
                latest = ndvi_results[0]
                data = {
                    'labels': ['最小值', '平均值', '最大值'],
                    'datasets': [{
                        'label': 'NDVI值',
                        'data': [latest.min_value, latest.mean_value, latest.max_value],
                        'backgroundColor': ['#F44336', '#4CAF50', '#2196F3']
                    }]
                }
            else:
                data = {'labels': [], 'datasets': []}
        
        else:
            data = {}
        
        return Response({
            'code': 200,
            'data': data
        })


class GeoJSONLayerView(APIView):
    """获取GeoJSON图层数据"""
    
    def get(self, request, pk):
        try:
            layer = MapLayer.objects.get(pk=pk)
        except MapLayer.DoesNotExist:
            raise Http404("图层不存在")
        
        if not layer.geojson_path:
            return Response({
                'code': 404,
                'message': 'GeoJSON数据不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        try:
            with open(layer.geojson_path, 'r', encoding='utf-8') as f:
                geojson_data = json.load(f)
            
            return Response({
                'code': 200,
                'data': geojson_data
            })
        except Exception as e:
            return Response({
                'code': 500,
                'message': f'读取GeoJSON失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TileLayerView(APIView):
    """瓦片图层配置"""
    
    def get(self, request):
        # 返回可用的瓦片图层配置
        tile_layers = [
            {
                'id': 'osm',
                'name': 'OpenStreetMap',
                'url': 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
                'attribution': '© OpenStreetMap contributors'
            },
            {
                'id': 'satellite',
                'name': '卫星影像',
                'url': 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                'attribution': '© Esri'
            },
            {
                'id': 'terrain',
                'name': '地形图',
                'url': 'https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png',
                'attribution': '© OpenTopoMap'
            }
        ]
        
        return Response({
            'code': 200,
            'data': tile_layers
        })
