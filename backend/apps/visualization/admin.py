from django.contrib import admin
from .models import MapLayer, MapBookmark, ChartConfig


@admin.register(MapLayer)
class MapLayerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'layer_type', 'is_visible', 'is_public', 'created_at')
    list_filter = ('layer_type', 'is_visible', 'is_public')
    search_fields = ('name',)
    ordering = ('z_index', '-created_at')


@admin.register(MapBookmark)
class MapBookmarkAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'user', 'center_lat', 'center_lng', 'zoom', 'created_at')
    list_filter = ('user',)
    search_fields = ('name',)
    ordering = ('-created_at',)


@admin.register(ChartConfig)
class ChartConfigAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'chart_type', 'data_source', 'is_public', 'created_at')
    list_filter = ('chart_type', 'is_public')
    search_fields = ('name',)
    ordering = ('-created_at',)
