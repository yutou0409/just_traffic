import os
import time
from django.conf import settings
from django.http import FileResponse, Http404
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from .models import MAEModel, MAEInferenceResult
from .serializers import MAEModelSerializer, MAEInferenceResultSerializer, MAEInferenceRequestSerializer
from apps.data_manager.models import DataFile
from services.mae_service import MAEService


class MAEModelListView(generics.ListAPIView):
    """MAE模型列表"""
    
    queryset = MAEModel.objects.all()
    serializer_class = MAEModelSerializer
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class MAEModelDetailView(generics.RetrieveUpdateAPIView):
    """MAE模型详情"""
    
    queryset = MAEModel.objects.all()
    serializer_class = MAEModelSerializer
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'code': 200,
            'data': serializer.data
        })
    
    def update(self, request, *args, **kwargs):
        if request.user.role != 'admin':
            return Response({
                'code': 403,
                'message': '无权限'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 如果设置为激活，则取消其他模型的激活状态
        if request.data.get('is_active'):
            MAEModel.objects.exclude(pk=kwargs['pk']).update(is_active=False)
        
        return super().update(request, *args, **kwargs)


class MAEInferenceView(APIView):
    """MAE推理"""
    
    def post(self, request):
        # 检查权限
        if request.user.role not in ['admin', 'analyst']:
            return Response({
                'code': 403,
                'message': '无权限执行此操作'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = MAEInferenceRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'code': 400,
                'message': '请求无效',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        file_id = serializer.validated_data['file_id']
        mask_ratio = serializer.validated_data['mask_ratio']
        
        try:
            data_file = DataFile.objects.get(pk=file_id)
        except DataFile.DoesNotExist:
            return Response({
                'code': 404,
                'message': '文件不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 获取激活的模型
        try:
            model = MAEModel.objects.get(is_active=True)
        except MAEModel.DoesNotExist:
            return Response({
                'code': 400,
                'message': '没有激活的模型'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 创建推理记录
        inference_result = MAEInferenceResult.objects.create(
            source_file=data_file,
            model=model,
            mask_ratio=mask_ratio,
            status='processing',
            created_by=request.user
        )
        
        try:
            start_time = time.time()
            
            # 执行推理
            mae_service = MAEService()
            result = mae_service.inference(
                image_path=data_file.local_path,
                mask_ratio=mask_ratio
            )
            
            processing_time = time.time() - start_time
            
            # 更新结果
            inference_result.status = 'completed'
            inference_result.original_image_path = result.get('original_path')
            inference_result.masked_image_path = result.get('masked_path')
            inference_result.reconstructed_image_path = result.get('reconstructed_path')
            inference_result.comparison_image_path = result.get('comparison_path')
            inference_result.mse = result.get('mse')
            inference_result.psnr = result.get('psnr')
            inference_result.ssim = result.get('ssim')
            inference_result.processing_time = processing_time
            inference_result.save()
            
            return Response({
                'code': 200,
                'message': 'MAE推理完成',
                'data': MAEInferenceResultSerializer(inference_result).data
            })
        
        except Exception as e:
            inference_result.status = 'failed'
            inference_result.error_message = str(e)
            inference_result.save()
            
            return Response({
                'code': 500,
                'message': f'MAE推理失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MAEInferenceResultListView(generics.ListAPIView):
    """MAE推理结果列表"""
    
    serializer_class = MAEInferenceResultSerializer
    
    def get_queryset(self):
        queryset = MAEInferenceResult.objects.all()
        file_id = self.request.query_params.get('file_id')
        status_param = self.request.query_params.get('status')
        
        if file_id:
            queryset = queryset.filter(source_file_id=file_id)
        if status_param:
            queryset = queryset.filter(status=status_param)
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class MAEInferenceResultDetailView(generics.RetrieveAPIView):
    """MAE推理结果详情"""
    
    queryset = MAEInferenceResult.objects.all()
    serializer_class = MAEInferenceResultSerializer
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'code': 200,
            'data': serializer.data
        })


class MAEImageView(APIView):
    """获取MAE处理图像"""
    permission_classes = [AllowAny]
    
    def get(self, request, pk, image_type):
        try:
            result = MAEInferenceResult.objects.get(pk=pk)
        except MAEInferenceResult.DoesNotExist:
            raise Http404("推理结果不存在")
        
        image_paths = {
            'original': result.original_image_path,
            'masked': result.masked_image_path,
            'reconstructed': result.reconstructed_image_path,
            'comparison': result.comparison_image_path,
        }
        
        file_path = image_paths.get(image_type)
        
        if not file_path or not os.path.exists(file_path):
            return Response({
                'code': 404,
                'message': '图像不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        return FileResponse(open(file_path, 'rb'), content_type='image/png')
