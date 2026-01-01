from rest_framework import serializers
from .models import DataFile, ProcessingTask, DataExport


class DataFileSerializer(serializers.ModelSerializer):
    """数据文件序列化器"""
    
    file_size_display = serializers.ReadOnlyField()
    uploader_name = serializers.CharField(source='uploader.username', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    file_type_display = serializers.CharField(source='get_file_type_display', read_only=True)
    
    class Meta:
        model = DataFile
        fields = (
            'id', 'name', 'original_name', 'file_type', 'file_type_display',
            'file_size', 'file_size_display', 'local_path', 'hdfs_path',
            'width', 'height', 'bands', 'crs', 'bounds',
            'status', 'status_display', 'is_cleaned', 'is_normalized',
            'uploader', 'uploader_name', 'description', 'tags',
            'created_at', 'updated_at'
        )
        read_only_fields = (
            'id', 'file_size', 'width', 'height', 'bands', 'crs', 'bounds',
            'status', 'is_cleaned', 'is_normalized', 'uploader',
            'created_at', 'updated_at'
        )


class DataFileUploadSerializer(serializers.Serializer):
    """数据文件上传序列化器"""
    
    file = serializers.FileField()
    description = serializers.CharField(required=False, allow_blank=True)
    tags = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    
    def validate_file(self, value):
        # 检查文件扩展名
        allowed_extensions = ['tif', 'tiff', 'img', 'geojson', 'shp']
        ext = value.name.split('.')[-1].lower()
        if ext not in allowed_extensions:
            raise serializers.ValidationError(
                f"不支持的文件格式。支持的格式: {', '.join(allowed_extensions)}"
            )
        
        # 检查文件大小 (最大500MB)
        max_size = 500 * 1024 * 1024
        if value.size > max_size:
            raise serializers.ValidationError("文件大小不能超过500MB")
        
        return value


class ProcessingTaskSerializer(serializers.ModelSerializer):
    """处理任务序列化器"""
    
    task_type_display = serializers.CharField(source='get_task_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    file_name = serializers.CharField(source='data_file.name', read_only=True)
    
    class Meta:
        model = ProcessingTask
        fields = (
            'id', 'data_file', 'file_name', 'task_type', 'task_type_display',
            'status', 'status_display', 'progress', 'result', 'error_message',
            'created_by', 'started_at', 'completed_at', 'created_at'
        )
        read_only_fields = (
            'id', 'status', 'progress', 'result', 'error_message',
            'started_at', 'completed_at', 'created_at'
        )


class DataExportSerializer(serializers.ModelSerializer):
    """数据导出序列化器"""
    
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    file_count = serializers.SerializerMethodField()
    
    class Meta:
        model = DataExport
        fields = (
            'id', 'files', 'file_path', 'status', 'status_display',
            'file_count', 'download_count', 'expires_at', 'created_at'
        )
        read_only_fields = ('id', 'file_path', 'status', 'download_count', 'expires_at', 'created_at')
    
    def get_file_count(self, obj):
        return obj.files.count()


class DataExportCreateSerializer(serializers.Serializer):
    """创建数据导出序列化器"""
    
    file_ids = serializers.ListField(
        child=serializers.IntegerField(),
        min_length=1,
        help_text='要导出的文件ID列表'
    )
    
    def validate_file_ids(self, value):
        existing_ids = DataFile.objects.filter(id__in=value).values_list('id', flat=True)
        missing_ids = set(value) - set(existing_ids)
        if missing_ids:
            raise serializers.ValidationError(f"文件ID不存在: {missing_ids}")
        return value
