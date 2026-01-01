from rest_framework import serializers
from .models import MAEModel, MAEInferenceResult


class MAEModelSerializer(serializers.ModelSerializer):
    """MAE模型序列化器"""
    
    class Meta:
        model = MAEModel
        fields = (
            'id', 'name', 'version', 'description', 'model_path',
            'input_size', 'patch_size', 'mask_ratio',
            'is_active', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')


class MAEInferenceResultSerializer(serializers.ModelSerializer):
    """MAE推理结果序列化器"""
    
    source_file_name = serializers.CharField(source='source_file.name', read_only=True)
    model_name = serializers.CharField(source='model.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = MAEInferenceResult
        fields = (
            'id', 'source_file', 'source_file_name', 'model', 'model_name',
            'status', 'status_display', 'mask_ratio',
            'original_image_path', 'masked_image_path',
            'reconstructed_image_path', 'comparison_image_path',
            'mse', 'psnr', 'ssim', 'error_message', 'processing_time',
            'created_by', 'created_by_name', 'created_at'
        )
        read_only_fields = (
            'id', 'status', 'original_image_path', 'masked_image_path',
            'reconstructed_image_path', 'comparison_image_path',
            'mse', 'psnr', 'ssim', 'error_message', 'processing_time',
            'created_by', 'created_at'
        )


class MAEInferenceRequestSerializer(serializers.Serializer):
    """MAE推理请求序列化器"""
    
    file_id = serializers.IntegerField(help_text='源文件ID')
    mask_ratio = serializers.FloatField(
        default=0.75,
        min_value=0.1,
        max_value=0.9,
        help_text='遮罩比例(0.1-0.9)'
    )
