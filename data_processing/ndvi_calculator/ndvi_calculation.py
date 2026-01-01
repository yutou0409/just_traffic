"""
NDVI计算模块
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap


class NDVICalculator:
    """NDVI计算器"""
    
    def __init__(self, output_dir=None):
        self.output_dir = output_dir or './output'
        os.makedirs(self.output_dir, exist_ok=True)
        
        # NDVI颜色映射
        self.cmap = LinearSegmentedColormap.from_list('ndvi', [
            (0.0, '#8B4513'),  # 棕色
            (0.3, '#FFD700'),  # 黄色
            (0.5, '#ADFF2F'),  # 黄绿色
            (0.7, '#32CD32'),  # 绿色
            (1.0, '#006400'),  # 深绿色
        ])
    
    def calculate(self, input_path, red_band=3, nir_band=4, output_prefix=None):
        """
        计算NDVI
        
        Args:
            input_path: 输入遥感影像路径
            red_band: 红色波段索引（从0开始）
            nir_band: 近红外波段索引
            output_prefix: 输出文件前缀
            
        Returns:
            NDVI数据和统计信息
        """
        try:
            import rasterio
            
            with rasterio.open(input_path) as src:
                # 读取波段
                red = src.read(red_band + 1).astype(np.float32)
                nir = src.read(nir_band + 1).astype(np.float32)
                profile = src.profile.copy()
        except ImportError:
            from PIL import Image
            img = Image.open(input_path)
            data = np.array(img).astype(np.float32)
            if len(data.shape) == 3:
                red = data[:, :, min(red_band, data.shape[2]-1)]
                nir = data[:, :, min(nir_band, data.shape[2]-1)]
            else:
                red = nir = data
            profile = None
        
        # 计算NDVI
        denominator = nir + red
        denominator[denominator == 0] = np.nan
        ndvi = (nir - red) / denominator
        ndvi = np.clip(ndvi, -1, 1)
        
        # 统计
        valid = ndvi[np.isfinite(ndvi)]
        stats = {
            'min': float(np.nanmin(valid)) if len(valid) > 0 else 0,
            'max': float(np.nanmax(valid)) if len(valid) > 0 else 0,
            'mean': float(np.nanmean(valid)) if len(valid) > 0 else 0,
            'std': float(np.nanstd(valid)) if len(valid) > 0 else 0,
        }
        
        # 植被分类统计
        total = np.sum(np.isfinite(ndvi))
        if total > 0:
            stats['high_veg'] = float(np.sum(ndvi > 0.5) / total * 100)
            stats['med_veg'] = float(np.sum((ndvi > 0.3) & (ndvi <= 0.5)) / total * 100)
            stats['low_veg'] = float(np.sum((ndvi > 0.1) & (ndvi <= 0.3)) / total * 100)
            stats['non_veg'] = float(np.sum(ndvi <= 0.1) / total * 100)
            stats['vegetation_ratio'] = float(np.sum(ndvi > 0.1) / total * 100)
        
        # 保存结果
        if output_prefix is None:
            basename = os.path.basename(input_path)
            output_prefix = os.path.splitext(basename)[0]
        
        # 保存NDVI图像
        ndvi_path = os.path.join(self.output_dir, f"{output_prefix}_ndvi.png")
        self._save_colormap(ndvi, ndvi_path)
        stats['ndvi_image'] = ndvi_path
        
        # 保存直方图
        hist_path = os.path.join(self.output_dir, f"{output_prefix}_histogram.png")
        self._save_histogram(valid, hist_path)
        stats['histogram'] = hist_path
        
        return ndvi, stats
    
    def _save_colormap(self, ndvi, output_path):
        """保存NDVI彩色图"""
        fig, ax = plt.subplots(figsize=(10, 8))
        ndvi_norm = (ndvi + 1) / 2
        im = ax.imshow(ndvi_norm, cmap=self.cmap, vmin=0, vmax=1)
        ax.axis('off')
        plt.colorbar(im, ax=ax, label='NDVI')
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
    
    def _save_histogram(self, values, output_path):
        """保存NDVI直方图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.hist(values, bins=50, range=(-1, 1), color='green', alpha=0.7, edgecolor='black')
        ax.set_xlabel('NDVI')
        ax.set_ylabel('Pixel Count')
        ax.set_title('NDVI Distribution')
        ax.grid(True, alpha=0.3)
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()


if __name__ == '__main__':
    calc = NDVICalculator('./output')
    # calc.calculate('satellite_image.tif', red_band=2, nir_band=3)
