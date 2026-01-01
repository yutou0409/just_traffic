from django.urls import path
from .views import (
    NDVIResultListView, NDVICalculateView, NDVIResultDetailView, NDVIImageView,
    VegetationAnalysisListView, VegetationAnalysisDetailView,
    RegionAnalysisView, AnalysisReportListView, GenerateReportView, DownloadReportView
)

urlpatterns = [
    # NDVI
    path('ndvi/', NDVIResultListView.as_view(), name='ndvi-list'),
    path('ndvi/calculate/', NDVICalculateView.as_view(), name='ndvi-calculate'),
    path('ndvi/<int:pk>/', NDVIResultDetailView.as_view(), name='ndvi-detail'),
    path('ndvi/<int:pk>/image/<str:image_type>/', NDVIImageView.as_view(), name='ndvi-image'),
    
    # 植被分析
    path('analysis/', VegetationAnalysisListView.as_view(), name='analysis-list'),
    path('analysis/region/', RegionAnalysisView.as_view(), name='region-analysis'),
    path('analysis/<int:pk>/', VegetationAnalysisDetailView.as_view(), name='analysis-detail'),
    
    # 报告
    path('reports/', AnalysisReportListView.as_view(), name='report-list'),
    path('reports/generate/', GenerateReportView.as_view(), name='generate-report'),
    path('reports/<int:pk>/download/', DownloadReportView.as_view(), name='download-report'),
]
