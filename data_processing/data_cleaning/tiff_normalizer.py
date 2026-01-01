"""
TIFF影像归一化处理
"""
import os
import numpy as np
from datetime import datetime


class TiffNormalizer:
    """TIFF影像归一化处理器"""
    
    def __init__(self, output_dir=None):
        self.output_dir = output_dir or './output'
        os.makedirs(self.output_dir, exist_ok=True)
    
    def normalize(self, input_path, output_path=None, method='minmax', 
                  clip_percentile=None, nodata_value=None):
        """
        归一化TIFF影像
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            method: 归一化方法 ('minmax', 'zscore', 'robust')
            clip_percentile: 裁剪百分位数 (low, high)
            nodata_value: 无效值
            
        Returns:
            归一化后的数据和输出路径
        """
        try:
            import rasterio
            
            with rasterio.open(input_path) as src:
                data = src.read().astype(np.float32)
                profile = src.profile.copy()
                
                # 处理无效值
                if nodata_value is not None:
                    mask = data == nodata_value
                    data[mask] = np.nan
                
                # 处理每个波段
                for i in range(data.shape[0]):
                    band = data[i]
                    valid_mask = np.isfinite(band)
                    
                    if not valid_mask.any():
                        continue
                    
                    # 裁剪异常值
                    if clip_percentile:
                        low, high = clip_percentile
                        p_low = np.nanpercentile(band, low)
                        p_high = np.nanpercentile(band, high)
                        band = np.clip(band, p_low, p_high)
                    
                    # 归一化
                    if method == 'minmax':
                        min_val = np.nanmin(band)
                        max_val = np.nanmax(band)
                        if max_val > min_val:
                            band = (band - min_val) / (max_val - min_val)
                    elif method == 'zscore':
                        mean_val = np.nanmean(band)
                        std_val = np.nanstd(band)
                        if std_val > 0:
                            band = (band - mean_val) / std_val
                    elif method == 'robust':
                        median_val = np.nanmedian(band)
                        q1 = np.nanpercentile(band, 25)
                        q3 = np.nanpercentile(band, 75)
                        iqr = q3 - q1
                        if iqr > 0:
                            band = (band - median_val) / iqr
                    
                    data[i] = band
                
                # 保存结果
                if output_path is None:
                    basename = os.path.basename(input_path)
                    name, ext = os.path.splitext(basename)
                    output_path = os.path.join(self.output_dir, f"{name}_normalized{ext}")
                
                profile.update(dtype='float32')
                
                with rasterio.open(output_path, 'w', **profile) as dst:
                    dst.write(data)
                
                return data, output_path
                
        except ImportError:
            print("rasterio not installed, using PIL fallback")
            return self._normalize_with_pil(input_path, output_path, method)
    
    def _normalize_with_pil(self, input_path, output_path, method):
        """使用PIL进行归一化（后备方案）"""
        from PIL import Image
        
        img = Image.open(input_path)
        data = np.array(img).astype(np.float32)
        
        if method == 'minmax':
            min_val, max_val = data.min(), data.max()
            if max_val > min_val:
                data = (data - min_val) / (max_val - min_val)
        
        # 转换回uint8
        data = (data * 255).astype(np.uint8)
        
        if output_path is None:
            basename = os.path.basename(input_path)
            name, ext = os.path.splitext(basename)
            output_path = os.path.join(self.output_dir, f"{name}_normalized.png")
        
        Image.fromarray(data).save(output_path)
        return data, output_path
    
    def batch_normalize(self, input_files, method='minmax', clip_percentile=None):
        """批量归一化处理"""
        results = []
        for filepath in input_files:
            try:
                data, output_path = self.normalize(filepath, method=method, 
                                                   clip_percentile=clip_percentile)
                results.append({
                    'input': filepath,
                    'output': output_path,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'input': filepath,
                    'output': None,
                    'status': 'failed',
                    'error': str(e)
                })
        return results


if __name__ == '__main__':
    normalizer = TiffNormalizer('./output')
    # 示例用法
    # normalizer.normalize('input.tif', method='minmax', clip_percentile=(2, 98))
