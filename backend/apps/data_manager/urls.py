from django.urls import path
from .views import (
    DataFileListView, DataFileUploadView, DataFileDetailView,
    DataExportCreateView, DataExportDownloadView, DataExportListView,
    ProcessingTaskListView
)

urlpatterns = [
    # 数据文件
    path('files/', DataFileListView.as_view(), name='file-list'),
    path('files/upload/', DataFileUploadView.as_view(), name='file-upload'),
    path('files/<int:pk>/', DataFileDetailView.as_view(), name='file-detail'),
    
    # 数据导出
    path('exports/', DataExportListView.as_view(), name='export-list'),
    path('exports/create/', DataExportCreateView.as_view(), name='export-create'),
    path('exports/<int:pk>/download/', DataExportDownloadView.as_view(), name='export-download'),
    
    # 处理任务
    path('tasks/', ProcessingTaskListView.as_view(), name='task-list'),
]
