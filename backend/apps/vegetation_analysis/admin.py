from django.contrib import admin
from .models import NDVIResult, VegetationAnalysis, AnalysisReport


@admin.register(NDVIResult)
class NDVIResultAdmin(admin.ModelAdmin):
    list_display = ('id', 'source_file', 'vegetation_ratio', 'mean_value', 'created_by', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('source_file__name',)
    ordering = ('-created_at',)


@admin.register(VegetationAnalysis)
class VegetationAnalysisAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'analysis_type', 'area_name', 'created_by', 'created_at')
    list_filter = ('analysis_type', 'created_at')
    search_fields = ('name', 'area_name')
    ordering = ('-created_at',)


@admin.register(AnalysisReport)
class AnalysisReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'analysis', 'format', 'status', 'created_by', 'created_at')
    list_filter = ('format', 'status')
    search_fields = ('title',)
    ordering = ('-created_at',)
