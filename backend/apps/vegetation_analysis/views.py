import os
from django.conf import settings
from django.http import FileResponse, Http404
from rest_framework import status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from .models import NDVIResult, VegetationAnalysis, AnalysisReport
from .serializers import (
    NDVIResultSerializer, NDVICalculateSerializer,
    VegetationAnalysisSerializer, AnalysisReportSerializer,
    GenerateReportSerializer, RegionAnalysisSerializer
)
from apps.data_manager.models import DataFile
from services.ndvi_service import NDVIService
from services.report_service import ReportService


class NDVIResultListView(generics.ListAPIView):
    """NDVI结果列表"""
    
    serializer_class = NDVIResultSerializer
    
    def get_queryset(self):
        queryset = NDVIResult.objects.all()
        file_id = self.request.query_params.get('file_id')
        if file_id:
            queryset = queryset.filter(source_file_id=file_id)
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class NDVICalculateView(APIView):
    """NDVI计算"""
    
    def post(self, request):
        # 检查权限
        if request.user.role not in ['admin', 'analyst']:
            return Response({
                'code': 403,
                'message': '无权限执行此操作'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = NDVICalculateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'code': 400,
                'message': '请求无效',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        file_id = serializer.validated_data['file_id']
        red_band = serializer.validated_data['red_band']
        nir_band = serializer.validated_data['nir_band']
        
        try:
            data_file = DataFile.objects.get(pk=file_id)
        except DataFile.DoesNotExist:
            return Response({
                'code': 404,
                'message': '文件不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        try:
            # 执行NDVI计算
            ndvi_service = NDVIService()
            result = ndvi_service.calculate(
                data_file.local_path,
                red_band=red_band,
                nir_band=nir_band
            )
            
            # 保存结果
            ndvi_result = NDVIResult.objects.create(
                source_file=data_file,
                min_value=result['min'],
                max_value=result['max'],
                mean_value=result['mean'],
                std_value=result['std'],
                vegetation_ratio=result['vegetation_ratio'],
                high_vegetation_ratio=result.get('high_vegetation', 0),
                medium_vegetation_ratio=result.get('medium_vegetation', 0),
                low_vegetation_ratio=result.get('low_vegetation', 0),
                non_vegetation_ratio=result.get('non_vegetation', 0),
                red_band=red_band,
                nir_band=nir_band,
                ndvi_image_path=result.get('ndvi_path'),
                colormap_image_path=result.get('colormap_path'),
                histogram_path=result.get('histogram_path'),
                created_by=request.user
            )
            
            return Response({
                'code': 200,
                'message': 'NDVI计算完成',
                'data': NDVIResultSerializer(ndvi_result).data
            })
        
        except Exception as e:
            return Response({
                'code': 500,
                'message': f'NDVI计算失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class NDVIResultDetailView(generics.RetrieveAPIView):
    """NDVI结果详情"""
    
    queryset = NDVIResult.objects.all()
    serializer_class = NDVIResultSerializer
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'code': 200,
            'data': serializer.data
        })


class NDVIImageView(APIView):
    """获取NDVI图像"""
    permission_classes = [AllowAny]
    
    def get(self, request, pk, image_type):
        try:
            ndvi_result = NDVIResult.objects.get(pk=pk)
        except NDVIResult.DoesNotExist:
            raise Http404("NDVI结果不存在")
        
        if image_type == 'ndvi':
            file_path = ndvi_result.ndvi_image_path
        elif image_type == 'colormap':
            file_path = ndvi_result.colormap_image_path
        elif image_type == 'histogram':
            file_path = ndvi_result.histogram_path
        else:
            return Response({
                'code': 400,
                'message': '无效的图像类型'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not file_path or not os.path.exists(file_path):
            return Response({
                'code': 404,
                'message': '图像不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        return FileResponse(open(file_path, 'rb'), content_type='image/png')


class VegetationAnalysisListView(generics.ListCreateAPIView):
    """植被分析列表"""
    
    serializer_class = VegetationAnalysisSerializer
    
    def get_queryset(self):
        queryset = VegetationAnalysis.objects.all()
        analysis_type = self.request.query_params.get('type')
        if analysis_type:
            queryset = queryset.filter(analysis_type=analysis_type)
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })
    
    def create(self, request, *args, **kwargs):
        if request.user.role not in ['admin', 'analyst']:
            return Response({
                'code': 403,
                'message': '无权限'
            }, status=status.HTTP_403_FORBIDDEN)
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(created_by=request.user)
        
        return Response({
            'code': 200,
            'message': '创建成功',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)


class VegetationAnalysisDetailView(generics.RetrieveUpdateDestroyAPIView):
    """植被分析详情"""
    
    queryset = VegetationAnalysis.objects.all()
    serializer_class = VegetationAnalysisSerializer
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({
            'code': 200,
            'data': serializer.data
        })


class RegionAnalysisView(APIView):
    """区域分析 - 用户选择区域后计算植被覆盖率"""
    
    def post(self, request):
        serializer = RegionAnalysisSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'code': 400,
                'message': '请求无效',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        ndvi_result_id = serializer.validated_data['ndvi_result_id']
        bounds = serializer.validated_data['bounds']
        area_name = serializer.validated_data.get('area_name', '')
        
        try:
            ndvi_result = NDVIResult.objects.get(pk=ndvi_result_id)
        except NDVIResult.DoesNotExist:
            return Response({
                'code': 404,
                'message': 'NDVI结果不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        try:
            ndvi_service = NDVIService()
            region_stats = ndvi_service.analyze_region(
                ndvi_result.ndvi_image_path,
                bounds
            )
            
            return Response({
                'code': 200,
                'message': '区域分析完成',
                'data': {
                    'area_name': area_name,
                    'bounds': bounds,
                    'statistics': region_stats
                }
            })
        except Exception as e:
            return Response({
                'code': 500,
                'message': f'区域分析失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AnalysisReportListView(generics.ListAPIView):
    """分析报告列表"""
    
    serializer_class = AnalysisReportSerializer
    
    def get_queryset(self):
        queryset = AnalysisReport.objects.all()
        if self.request.user.role not in ['admin', 'analyst']:
            queryset = queryset.filter(created_by=self.request.user)
        return queryset
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        return Response({
            'code': 200,
            'data': response.data
        })


class GenerateReportView(APIView):
    """生成分析报告"""
    
    def post(self, request):
        serializer = GenerateReportSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'code': 400,
                'message': '请求无效',
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        analysis_id = serializer.validated_data['analysis_id']
        
        try:
            analysis = VegetationAnalysis.objects.get(pk=analysis_id)
        except VegetationAnalysis.DoesNotExist:
            return Response({
                'code': 404,
                'message': '分析不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 创建报告记录
        report = AnalysisReport.objects.create(
            title=serializer.validated_data['title'],
            analysis=analysis,
            format=serializer.validated_data['format'],
            include_charts=serializer.validated_data['include_charts'],
            include_maps=serializer.validated_data['include_maps'],
            include_statistics=serializer.validated_data['include_statistics'],
            custom_content=serializer.validated_data.get('custom_content', ''),
            status='generating',
            created_by=request.user
        )
        
        try:
            # 生成报告
            report_service = ReportService()
            file_path = report_service.generate(
                analysis=analysis,
                report=report
            )
            
            report.file_path = file_path
            report.status = 'ready'
            report.save()
            
            return Response({
                'code': 200,
                'message': '报告生成成功',
                'data': AnalysisReportSerializer(report).data
            })
        except Exception as e:
            report.status = 'failed'
            report.save()
            return Response({
                'code': 500,
                'message': f'报告生成失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class DownloadReportView(APIView):
    """下载分析报告"""
    
    def get(self, request, pk):
        try:
            report = AnalysisReport.objects.get(pk=pk)
        except AnalysisReport.DoesNotExist:
            raise Http404("报告不存在")
        
        if report.status != 'ready':
            return Response({
                'code': 400,
                'message': '报告未准备好'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not report.file_path or not os.path.exists(report.file_path):
            return Response({
                'code': 404,
                'message': '报告文件不存在'
            }, status=status.HTTP_404_NOT_FOUND)
        
        content_types = {
            'pdf': 'application/pdf',
            'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'html': 'text/html'
        }
        
        response = FileResponse(
            open(report.file_path, 'rb'),
            content_type=content_types.get(report.format, 'application/octet-stream')
        )
        response['Content-Disposition'] = f'attachment; filename="{report.title}.{report.format}"'
        return response
