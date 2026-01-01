"""
数据截断处理
"""
import os
import numpy as np


class DataTruncator:
    """数据截断处理器"""
    
    def __init__(self, output_dir=None):
        self.output_dir = output_dir or './output'
        os.makedirs(self.output_dir, exist_ok=True)
    
    def truncate(self, input_path, output_path=None, method='percentile',
                 low=2, high=98, absolute_min=None, absolute_max=None):
        """
        截断数据中的异常值
        
        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            method: 截断方法 ('percentile', 'absolute', 'iqr')
            low: 低百分位或绝对最小值
            high: 高百分位或绝对最大值
            absolute_min: 绝对最小值
            absolute_max: 绝对最大值
            
        Returns:
            截断后的数据和统计信息
        """
        try:
            import rasterio
            
            with rasterio.open(input_path) as src:
                data = src.read().astype(np.float32)
                profile = src.profile.copy()
                
                stats = {'bands': []}
                
                for i in range(data.shape[0]):
                    band = data[i]
                    original_stats = {
                        'min': float(np.nanmin(band)),
                        'max': float(np.nanmax(band)),
                        'mean': float(np.nanmean(band))
                    }
                    
                    if method == 'percentile':
                        p_low = np.nanpercentile(band, low)
                        p_high = np.nanpercentile(band, high)
                        band = np.clip(band, p_low, p_high)
                    
                    elif method == 'absolute':
                        if absolute_min is not None:
                            band = np.maximum(band, absolute_min)
                        if absolute_max is not None:
                            band = np.minimum(band, absolute_max)
                    
                    elif method == 'iqr':
                        q1 = np.nanpercentile(band, 25)
                        q3 = np.nanpercentile(band, 75)
                        iqr = q3 - q1
                        lower_bound = q1 - 1.5 * iqr
                        upper_bound = q3 + 1.5 * iqr
                        band = np.clip(band, lower_bound, upper_bound)
                    
                    data[i] = band
                    
                    truncated_stats = {
                        'min': float(np.nanmin(band)),
                        'max': float(np.nanmax(band)),
                        'mean': float(np.nanmean(band))
                    }
                    
                    stats['bands'].append({
                        'band': i + 1,
                        'original': original_stats,
                        'truncated': truncated_stats
                    })
                
                # 保存结果
                if output_path is None:
                    basename = os.path.basename(input_path)
                    name, ext = os.path.splitext(basename)
                    output_path = os.path.join(self.output_dir, f"{name}_truncated{ext}")
                
                profile.update(dtype='float32')
                
                with rasterio.open(output_path, 'w', **profile) as dst:
                    dst.write(data)
                
                stats['output_path'] = output_path
                return data, stats
                
        except ImportError:
            print("rasterio not installed")
            return None, {'error': 'rasterio not installed'}
    
    def remove_outliers(self, data, method='zscore', threshold=3):
        """
        移除异常值
        
        Args:
            data: numpy数组
            method: 检测方法 ('zscore', 'iqr')
            threshold: 阈值
            
        Returns:
            处理后的数据和异常值掩码
        """
        if method == 'zscore':
            mean = np.nanmean(data)
            std = np.nanstd(data)
            z_scores = np.abs((data - mean) / std)
            outlier_mask = z_scores > threshold
        
        elif method == 'iqr':
            q1 = np.nanpercentile(data, 25)
            q3 = np.nanpercentile(data, 75)
            iqr = q3 - q1
            lower_bound = q1 - threshold * iqr
            upper_bound = q3 + threshold * iqr
            outlier_mask = (data < lower_bound) | (data > upper_bound)
        
        else:
            outlier_mask = np.zeros_like(data, dtype=bool)
        
        # 将异常值替换为NaN
        cleaned_data = data.copy()
        cleaned_data[outlier_mask] = np.nan
        
        return cleaned_data, outlier_mask


if __name__ == '__main__':
    truncator = DataTruncator('./output')
    # 示例用法
    # truncator.truncate('input.tif', method='percentile', low=2, high=98)
