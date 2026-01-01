"""
栅格数据处理服务
"""
import os
import numpy as np
from PIL import Image


class RasterService:
    """栅格数据处理服务"""
    
    @staticmethod
    def get_metadata(file_path):
        """
        获取栅格文件元数据
        
        Args:
            file_path: 文件路径
            
        Returns:
            元数据字典
        """
        try:
            import rasterio
            
            with rasterio.open(file_path) as dataset:
                metadata = {
                    'width': dataset.width,
                    'height': dataset.height,
                    'bands': dataset.count,
                    'crs': str(dataset.crs) if dataset.crs else None,
                    'bounds': {
                        'left': dataset.bounds.left,
                        'bottom': dataset.bounds.bottom,
                        'right': dataset.bounds.right,
                        'top': dataset.bounds.top
                    } if dataset.bounds else None,
                    'transform': list(dataset.transform) if dataset.transform else None,
                    'dtype': str(dataset.dtypes[0]) if dataset.dtypes else None,
                    'nodata': dataset.nodata
                }
                return metadata
        except ImportError:
            # 使用PIL作为后备
            try:
                img = Image.open(file_path)
                return {
                    'width': img.width,
                    'height': img.height,
                    'bands': len(img.getbands()),
                    'crs': None,
                    'bounds': None
                }
            except Exception as e:
                return {'error': str(e)}
        except Exception as e:
            return {'error': str(e)}
    
    @staticmethod
    def read_raster(file_path, bands=None):
        """
        读取栅格数据
        
        Args:
            file_path: 文件路径
            bands: 要读取的波段列表（从1开始）
            
        Returns:
            numpy数组
        """
        try:
            import rasterio
            
            with rasterio.open(file_path) as dataset:
                if bands:
                    data = dataset.read(bands)
                else:
                    data = dataset.read()
                return data, dataset.profile
        except ImportError:
            # 使用PIL作为后备
            img = Image.open(file_path)
            data = np.array(img)
            if len(data.shape) == 2:
                data = np.expand_dims(data, axis=0)
            elif len(data.shape) == 3:
                data = np.transpose(data, (2, 0, 1))
            return data, None
    
    @staticmethod
    def write_raster(file_path, data, profile=None, crs=None):
        """
        写入栅格数据
        
        Args:
            file_path: 输出文件路径
            data: numpy数组
            profile: 栅格配置
            crs: 坐标参考系统
        """
        try:
            import rasterio
            
            if profile is None:
                profile = {
                    'driver': 'GTiff',
                    'dtype': data.dtype,
                    'width': data.shape[-1],
                    'height': data.shape[-2],
                    'count': data.shape[0] if len(data.shape) == 3 else 1,
                    'crs': crs
                }
            
            with rasterio.open(file_path, 'w', **profile) as dst:
                if len(data.shape) == 2:
                    dst.write(data, 1)
                else:
                    dst.write(data)
        except ImportError:
            # 使用PIL作为后备
            if len(data.shape) == 3:
                data = np.transpose(data, (1, 2, 0))
            if len(data.shape) == 2 or data.shape[-1] == 1:
                img = Image.fromarray(data.squeeze().astype(np.uint8), mode='L')
            elif data.shape[-1] == 3:
                img = Image.fromarray(data.astype(np.uint8), mode='RGB')
            elif data.shape[-1] == 4:
                img = Image.fromarray(data.astype(np.uint8), mode='RGBA')
            else:
                img = Image.fromarray(data[:, :, :3].astype(np.uint8), mode='RGB')
            img.save(file_path)
    
    @staticmethod
    def normalize(data, method='minmax', clip_percentile=None):
        """
        归一化数据
        
        Args:
            data: numpy数组
            method: 归一化方法 ('minmax', 'zscore', 'robust')
            clip_percentile: 裁剪百分位数，如 (2, 98)
            
        Returns:
            归一化后的数据
        """
        data = data.astype(np.float32)
        
        # 处理无效值
        valid_mask = np.isfinite(data)
        if not valid_mask.all():
            data = np.where(valid_mask, data, np.nan)
        
        # 裁剪异常值
        if clip_percentile:
            low, high = clip_percentile
            p_low = np.nanpercentile(data, low)
            p_high = np.nanpercentile(data, high)
            data = np.clip(data, p_low, p_high)
        
        if method == 'minmax':
            min_val = np.nanmin(data)
            max_val = np.nanmax(data)
            if max_val > min_val:
                data = (data - min_val) / (max_val - min_val)
            else:
                data = np.zeros_like(data)
        
        elif method == 'zscore':
            mean_val = np.nanmean(data)
            std_val = np.nanstd(data)
            if std_val > 0:
                data = (data - mean_val) / std_val
            else:
                data = np.zeros_like(data)
        
        elif method == 'robust':
            median_val = np.nanmedian(data)
            q1 = np.nanpercentile(data, 25)
            q3 = np.nanpercentile(data, 75)
            iqr = q3 - q1
            if iqr > 0:
                data = (data - median_val) / iqr
            else:
                data = np.zeros_like(data)
        
        return data
    
    @staticmethod
    def clip_to_bounds(data, bounds, transform):
        """
        裁剪数据到指定边界
        
        Args:
            data: numpy数组
            bounds: 边界字典 {minLat, maxLat, minLng, maxLng}
            transform: 仿射变换参数
            
        Returns:
            裁剪后的数据
        """
        # 实现边界裁剪逻辑
        # 这里需要根据实际的坐标系统进行转换
        return data
