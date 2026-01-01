from django.contrib import admin
from .models import DataFile, ProcessingTask, DataExport


@admin.register(DataFile)
class DataFileAdmin(admin.ModelAdmin):
    list_display = ('name', 'original_name', 'file_type', 'file_size_display', 'status', 'uploader', 'created_at')
    list_filter = ('file_type', 'status', 'is_cleaned', 'is_normalized')
    search_fields = ('name', 'original_name', 'uploader__username')
    ordering = ('-created_at',)


@admin.register(ProcessingTask)
class ProcessingTaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'data_file', 'task_type', 'status', 'progress', 'created_by', 'created_at')
    list_filter = ('task_type', 'status')
    ordering = ('-created_at',)


@admin.register(DataExport)
class DataExportAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'download_count', 'created_at', 'expires_at')
    list_filter = ('status',)
    ordering = ('-created_at',)
