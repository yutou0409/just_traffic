from django.urls import path
from .views import (
    MapLayerListView, MapLayerDetailView,
    MapBookmarkListView, MapBookmarkDetailView,
    ChartConfigListView, VegetationStatsView,
    VegetationChartDataView, GeoJSONLayerView, TileLayerView
)

urlpatterns = [
    # 地图图层
    path('layers/', MapLayerListView.as_view(), name='layer-list'),
    path('layers/<int:pk>/', MapLayerDetailView.as_view(), name='layer-detail'),
    path('layers/<int:pk>/geojson/', GeoJSONLayerView.as_view(), name='layer-geojson'),
    
    # 地图书签
    path('bookmarks/', MapBookmarkListView.as_view(), name='bookmark-list'),
    path('bookmarks/<int:pk>/', MapBookmarkDetailView.as_view(), name='bookmark-detail'),
    
    # 图表配置
    path('charts/', ChartConfigListView.as_view(), name='chart-list'),
    
    # 数据接口
    path('stats/', VegetationStatsView.as_view(), name='vegetation-stats'),
    path('chart-data/', VegetationChartDataView.as_view(), name='chart-data'),
    path('tile-layers/', TileLayerView.as_view(), name='tile-layers'),
]
