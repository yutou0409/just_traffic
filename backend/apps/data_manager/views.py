import os
import uuid
import zipfile
from datetime import timedelta
from django.conf import settings
from django.http import FileResponse, Http404
from django.utils import timezone
from rest_framework import status, generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser

from .models import DataFile, ProcessingTask, DataExport
from .serializers import (
    DataFileSerializer, DataFileUploadSerializer,
    ProcessingTaskSerializer, DataExportSerializer, DataExportCreateSerializer
)
from services.hdfs_service import HDFSService
from services.raster_service import RasterService


class DataFileListView(generics.ListAPIView):
    """数据文件列表"""
    
    serializer_class = DataFileSerializer
    
    def get_queryset(self):
        queryset = DataFile.objects.all()
        
        # 根据用户角色过滤
        if self.request.user.role not in ['admin', 'analyst']:
            queryset = queryset.filter(status='completed')
        
        # 过滤参数
        file_type = self.request.query_params.get('file_type')
        status_param = self.request.query_params.get('status')
        search = self.request.query_params.get('search')
        
        if file_type:
            queryset = queryset.filter(file_type=file_type)
        if status_param:
            queryset = queryset.filter(status=status_param)
        if search:
            queryset = queryset.filter(name__icontains=search)
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class DataFileUploadView(APIView):
    """数据文件上传"""
    
    parser_classes = (MultiPartParser, FormParser)
    
    def post(self, request):
        # 检查权限
        if request.user.role not in ['admin', 'analyst']:
            return Response({
                'code': 403,
                'message': '无权限上传文件'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = DataFileUploadSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'code': 400,
                'message': '上传失败',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        uploaded_file = serializer.validated_data['file']
        description = serializer.validated_data.get('description', '')
        tags = serializer.validated_data.get('tags', [])
        
        # 生成唯一文件名
        ext = uploaded_file.name.split('.')[-1].lower()
        unique_name = f"{uuid.uuid4().hex}.{ext}"
        
        # 保存文件到本地
        local_dir = os.path.join(settings.MEDIA_ROOT, 'uploads', timezone.now().strftime('%Y/%m'))
        os.makedirs(local_dir, exist_ok=True)
        local_path = os.path.join(local_dir, unique_name)
        
        with open(local_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
        
        # 获取文件元数据
        metadata = {}
        if ext in ['tif', 'tiff']:
            try:
                metadata = RasterService.get_metadata(local_path)
            except Exception as e:
                metadata = {'error': str(e)}
        
        # 创建数据文件记录
        data_file = DataFile.objects.create(
            name=unique_name,
            original_name=uploaded_file.name,
            file_type=ext,
            file_size=uploaded_file.size,
            local_path=local_path,
            width=metadata.get('width'),
            height=metadata.get('height'),
            bands=metadata.get('bands'),
            crs=metadata.get('crs'),
            bounds=metadata.get('bounds'),
            uploader=request.user,
            description=description,
            tags=tags,
            status='pending'
        )
        
        # 尝试上传到HDFS
        try:
            hdfs_service = HDFSService()
            hdfs_path = hdfs_service.upload_file(local_path, unique_name)
            data_file.hdfs_path = hdfs_path
            data_file.status = 'completed'
            data_file.save()
        except Exception as e:
            # HDFS上传失败，但本地文件已保存
            data_file.status = 'completed'
            data_file.save()
        
        return Response({
            'code': 200,
            'message': '上传成功',
            'data': DataFileSerializer(data_file).data
        }, status=status.HTTP_201_CREATED)


class DataFileDetailView(generics.RetrieveUpdateDestroyAPIView):
    """数据文件详情"""
    
    queryset = DataFile.objects.all()
    serializer_class = DataFileSerializer
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'code': 200,
            'data': serializer.data
        })
    
    def update(self, request, *args, **kwargs):
        if request.user.role not in ['admin', 'analyst']:
            return Response({
                'code': 403,
                'message': '无权限修改'
            }, status=status.HTTP_403_FORBIDDEN)
        
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response({
            'code': 200,
            'message': '更新成功',
            'data': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        if request.user.role != 'admin':
            return Response({
                'code': 403,
                'message': '无权限删除'
            }, status=status.HTTP_403_FORBIDDEN)
        
        instance = self.get_object()
        
        # 删除本地文件
        if instance.local_path and os.path.exists(instance.local_path):
            os.remove(instance.local_path)
        
        # 删除HDFS文件
        if instance.hdfs_path:
            try:
                hdfs_service = HDFSService()
                hdfs_service.delete_file(instance.hdfs_path)
            except Exception:
                pass
        
        instance.delete()
        
        return Response({
            'code': 200,
            'message': '删除成功'
        })


class DataExportCreateView(APIView):
    """创建数据导出"""
    
    def post(self, request):
        serializer = DataExportCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'code': 400,
                'message': '请求无效',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        file_ids = serializer.validated_data['file_ids']
        files = DataFile.objects.filter(id__in=file_ids)
        
        # 创建导出记录
        export = DataExport.objects.create(
            user=request.user,
            status='processing',
            expires_at=timezone.now() + timedelta(hours=24)
        )
        export.files.set(files)
        
        # 创建压缩包
        export_dir = os.path.join(settings.MEDIA_ROOT, 'exports')
        os.makedirs(export_dir, exist_ok=True)
        zip_name = f"export_{export.id}_{uuid.uuid4().hex[:8]}.zip"
        zip_path = os.path.join(export_dir, zip_name)
        
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file in files:
                    if file.local_path and os.path.exists(file.local_path):
                        zipf.write(file.local_path, file.original_name)
                    elif file.hdfs_path:
                        # 从HDFS下载
                        try:
                            hdfs_service = HDFSService()
                            temp_path = hdfs_service.download_file(file.hdfs_path)
                            zipf.write(temp_path, file.original_name)
                            os.remove(temp_path)
                        except Exception:
                            pass
            
            export.file_path = zip_path
            export.status = 'ready'
            export.save()
            
            return Response({
                'code': 200,
                'message': '导出成功',
                'data': DataExportSerializer(export).data
            })
        
        except Exception as e:
            export.status = 'expired'
            export.save()
            return Response({
                'code': 500,
                'message': f'导出失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DataExportDownloadView(APIView):
    """下载导出文件"""
    
    def get(self, request, pk):
        try:
            export = DataExport.objects.get(pk=pk, user=request.user)
        except DataExport.DoesNotExist:
            raise Http404("导出记录不存在")
        
        if export.status != 'ready':
            return Response({
                'code': 400,
                'message': '文件未准备好或已过期'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not export.file_path or not os.path.exists(export.file_path):
            return Response({
                'code': 404,
                'message': '文件不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 更新下载次数
        export.download_count += 1
        export.save()
        
        response = FileResponse(
            open(export.file_path, 'rb'),
            content_type='application/zip'
        )
        response['Content-Disposition'] = f'attachment; filename="vegetation_data_{export.id}.zip"'
        return response


class DataExportListView(generics.ListAPIView):
    """导出记录列表"""
    
    serializer_class = DataExportSerializer
    
    def get_queryset(self):
        return DataExport.objects.filter(user=self.request.user)
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class ProcessingTaskListView(generics.ListAPIView):
    """处理任务列表"""
    
    serializer_class = ProcessingTaskSerializer
    
    def get_queryset(self):
        queryset = ProcessingTask.objects.all()
        if self.request.user.role not in ['admin', 'analyst']:
            queryset = queryset.filter(created_by=self.request.user)
        
        task_type = self.request.query_params.get('task_type')
        status_param = self.request.query_params.get('status')
        
        if task_type:
            queryset = queryset.filter(task_type=task_type)
        if status_param:
            queryset = queryset.filter(status=status_param)
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })
