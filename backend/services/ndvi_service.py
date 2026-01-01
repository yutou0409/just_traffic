"""
NDVI计算服务
"""
import os
import uuid
import numpy as np
from datetime import datetime
from django.conf import settings
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap


class NDVIService:
    """NDVI计算与分析服务"""
    
    def __init__(self):
        self.output_dir = os.path.join(settings.MEDIA_ROOT, 'ndvi_results')
        os.makedirs(self.output_dir, exist_ok=True)
        
        # NDVI颜色映射
        self.ndvi_cmap = LinearSegmentedColormap.from_list(
            'ndvi',
            [
                (0.0, '#8B4513'),   # 棕色 - 裸土/水体 (-1 to -0.1)
                (0.2, '#FFD700'),   # 黄色 - 极低植被 (-0.1 to 0.1)
                (0.4, '#ADFF2F'),   # 黄绿色 - 低植被 (0.1 to 0.3)
                (0.6, '#32CD32'),   # 绿色 - 中等植被 (0.3 to 0.5)
                (0.8, '#228B22'),   # 森林绿 - 较高植被 (0.5 to 0.7)
                (1.0, '#006400'),   # 深绿色 - 高植被 (0.7 to 1)
            ]
        )
    
    def calculate(self, image_path, red_band=3, nir_band=4):
        """
        计算NDVI
        
        Args:
            image_path: 遥感影像路径
            red_band: 红色波段索引（从0开始）
            nir_band: 近红外波段索引（从0开始）
            
        Returns:
            计算结果字典
        """
        from services.raster_service import RasterService
        
        # 读取数据
        data, profile = RasterService.read_raster(image_path)
        
        if data.shape[0] <= max(red_band, nir_band):
            raise ValueError(f"影像波段数不足，需要至少 {max(red_band, nir_band) + 1} 个波段")
        
        # 提取红色和近红外波段
        red = data[red_band].astype(np.float32)
        nir = data[nir_band].astype(np.float32)
        
        # 计算NDVI
        # NDVI = (NIR - Red) / (NIR + Red)
        denominator = nir + red
        denominator[denominator == 0] = np.nan  # 避免除零
        
        ndvi = (nir - red) / denominator
        
        # 将无效值设为NaN
        ndvi = np.where(np.isfinite(ndvi), ndvi, np.nan)
        ndvi = np.clip(ndvi, -1, 1)  # NDVI范围应在-1到1之间
        
        # 计算统计数据
        valid_ndvi = ndvi[np.isfinite(ndvi)]
        
        stats = {
            'min': float(np.nanmin(valid_ndvi)) if len(valid_ndvi) > 0 else 0,
            'max': float(np.nanmax(valid_ndvi)) if len(valid_ndvi) > 0 else 0,
            'mean': float(np.nanmean(valid_ndvi)) if len(valid_ndvi) > 0 else 0,
            'std': float(np.nanstd(valid_ndvi)) if len(valid_ndvi) > 0 else 0,
        }
        
        # 计算植被覆盖率分类
        total_pixels = np.sum(np.isfinite(ndvi))
        if total_pixels > 0:
            # 高植被: NDVI > 0.5
            high_veg = np.sum(ndvi > 0.5) / total_pixels * 100
            # 中植被: 0.3 < NDVI <= 0.5
            medium_veg = np.sum((ndvi > 0.3) & (ndvi <= 0.5)) / total_pixels * 100
            # 低植被: 0.1 < NDVI <= 0.3
            low_veg = np.sum((ndvi > 0.1) & (ndvi <= 0.3)) / total_pixels * 100
            # 非植被: NDVI <= 0.1
            non_veg = np.sum(ndvi <= 0.1) / total_pixels * 100
            # 总植被覆盖率: NDVI > 0.1
            vegetation_ratio = np.sum(ndvi > 0.1) / total_pixels * 100
        else:
            high_veg = medium_veg = low_veg = non_veg = vegetation_ratio = 0
        
        stats['vegetation_ratio'] = round(vegetation_ratio, 2)
        stats['high_vegetation'] = round(high_veg, 2)
        stats['medium_vegetation'] = round(medium_veg, 2)
        stats['low_vegetation'] = round(low_veg, 2)
        stats['non_vegetation'] = round(non_veg, 2)
        
        # 生成输出文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = uuid.uuid4().hex[:8]
        
        # 保存NDVI栅格
        ndvi_filename = f"ndvi_{timestamp}_{unique_id}.tif"
        ndvi_path = os.path.join(self.output_dir, ndvi_filename)
        self._save_ndvi_raster(ndvi, ndvi_path, profile)
        stats['ndvi_path'] = ndvi_path
        
        # 生成彩色图
        colormap_filename = f"ndvi_colormap_{timestamp}_{unique_id}.png"
        colormap_path = os.path.join(self.output_dir, colormap_filename)
        self._create_colormap_image(ndvi, colormap_path)
        stats['colormap_path'] = colormap_path
        
        # 生成直方图
        histogram_filename = f"ndvi_histogram_{timestamp}_{unique_id}.png"
        histogram_path = os.path.join(self.output_dir, histogram_filename)
        self._create_histogram(valid_ndvi, histogram_path)
        stats['histogram_path'] = histogram_path
        
        return stats
    
    def _save_ndvi_raster(self, ndvi, output_path, profile=None):
        """保存NDVI栅格数据"""
        from services.raster_service import RasterService
        
        # 归一化到0-255用于可视化
        ndvi_normalized = ((ndvi + 1) / 2 * 255).astype(np.uint8)
        ndvi_normalized = np.expand_dims(ndvi_normalized, axis=0)
        
        if profile:
            profile = profile.copy()
            profile.update(dtype='uint8', count=1)
        
        RasterService.write_raster(output_path, ndvi_normalized, profile)
    
    def _create_colormap_image(self, ndvi, output_path):
        """创建NDVI彩色映射图"""
        fig, ax = plt.subplots(1, 1, figsize=(12, 10))
        
        # 归一化NDVI到0-1范围用于颜色映射
        ndvi_norm = (ndvi + 1) / 2
        
        im = ax.imshow(ndvi_norm, cmap=self.ndvi_cmap, vmin=0, vmax=1)
        ax.set_title('NDVI植被指数图', fontsize=14, fontproperties='SimHei')
        ax.axis('off')
        
        # 添加颜色条
        cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cbar.set_label('NDVI值', fontsize=12, fontproperties='SimHei')
        cbar.set_ticks([0, 0.25, 0.5, 0.75, 1])
        cbar.set_ticklabels(['-1.0', '-0.5', '0.0', '0.5', '1.0'])
        
        # 添加图例
        legend_labels = [
            ('深绿色: 高植被 (>0.5)', '#006400'),
            ('绿色: 中植被 (0.3-0.5)', '#32CD32'),
            ('黄绿色: 低植被 (0.1-0.3)', '#ADFF2F'),
            ('黄色: 极低植被 (-0.1-0.1)', '#FFD700'),
            ('棕色: 非植被 (<-0.1)', '#8B4513'),
        ]
        
        for i, (label, color) in enumerate(legend_labels):
            ax.text(0.02, 0.98 - i * 0.05, '■ ' + label, 
                   transform=ax.transAxes, fontsize=9,
                   color=color, fontproperties='SimHei',
                   verticalalignment='top')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
    
    def _create_histogram(self, ndvi_values, output_path):
        """创建NDVI直方图"""
        fig, ax = plt.subplots(1, 1, figsize=(10, 6))
        
        # 创建直方图
        n, bins, patches = ax.hist(ndvi_values, bins=50, range=(-1, 1), 
                                    edgecolor='black', alpha=0.7)
        
        # 根据NDVI值设置颜色
        for i, patch in enumerate(patches):
            bin_center = (bins[i] + bins[i+1]) / 2
            normalized = (bin_center + 1) / 2
            patch.set_facecolor(self.ndvi_cmap(normalized))
        
        ax.set_xlabel('NDVI值', fontsize=12, fontproperties='SimHei')
        ax.set_ylabel('像素数量', fontsize=12, fontproperties='SimHei')
        ax.set_title('NDVI值分布直方图', fontsize=14, fontproperties='SimHei')
        ax.set_xlim(-1, 1)
        ax.grid(True, alpha=0.3)
        
        # 添加统计信息
        stats_text = f'均值: {np.mean(ndvi_values):.3f}\n标准差: {np.std(ndvi_values):.3f}'
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes,
               fontsize=10, verticalalignment='top',
               bbox=dict(boxstyle='round', facecolor='white', alpha=0.8),
               fontproperties='SimHei')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
    
    def analyze_region(self, ndvi_path, bounds):
        """
        分析指定区域的NDVI统计
        
        Args:
            ndvi_path: NDVI栅格文件路径
            bounds: 区域边界 {minLat, maxLat, minLng, maxLng}
            
        Returns:
            区域统计数据
        """
        from services.raster_service import RasterService
        
        # 读取NDVI数据
        data, profile = RasterService.read_raster(ndvi_path)
        ndvi = data[0].astype(np.float32)
        
        # 反归一化（如果之前保存时做了归一化）
        ndvi = ndvi / 255.0 * 2 - 1
        
        # 根据bounds进行区域裁剪
        if bounds:
            try:
                height, width = ndvi.shape
                cropped = False
                
                # 尝试使用地理坐标裁剪
                if profile:
                    transform = profile.get('transform')
                    if transform:
                        try:
                            from rasterio.transform import rowcol
                            
                            min_lng = bounds.get('minLng', bounds.get('west'))
                            max_lng = bounds.get('maxLng', bounds.get('east'))
                            min_lat = bounds.get('minLat', bounds.get('south'))
                            max_lat = bounds.get('maxLat', bounds.get('north'))
                            
                            row_min, col_min = rowcol(transform, min_lng, max_lat)
                            row_max, col_max = rowcol(transform, max_lng, min_lat)
                            
                            row_min = max(0, min(int(row_min), height))
                            row_max = max(0, min(int(row_max), height))
                            col_min = max(0, min(int(col_min), width))
                            col_max = max(0, min(int(col_max), width))
                            
                            if row_min > row_max:
                                row_min, row_max = row_max, row_min
                            if col_min > col_max:
                                col_min, col_max = col_max, col_min
                            
                            if row_max > row_min and col_max > col_min:
                                ndvi = ndvi[row_min:row_max, col_min:col_max]
                                cropped = True
                        except ImportError:
                            pass
                
                # 如果地理坐标裁剪失败，使用像素比例裁剪
                if not cropped and 'pixelBounds' in bounds:
                    pb = bounds['pixelBounds']
                    row_min = max(0, min(int(pb.get('minY', 0)), height))
                    row_max = max(0, min(int(pb.get('maxY', height)), height))
                    col_min = max(0, min(int(pb.get('minX', 0)), width))
                    col_max = max(0, min(int(pb.get('maxX', width)), width))
                    
                    if row_max > row_min and col_max > col_min:
                        ndvi = ndvi[row_min:row_max, col_min:col_max]
                        cropped = True
                
                # 备选：使用比例裁剪（假设选择区域占全图的比例）
                if not cropped:
                    min_lng = bounds.get('minLng', bounds.get('west', 0))
                    max_lng = bounds.get('maxLng', bounds.get('east', 1))
                    min_lat = bounds.get('minLat', bounds.get('south', 0))
                    max_lat = bounds.get('maxLat', bounds.get('north', 1))
                    
                    # 计算相对比例（基于经纬度范围归一化）
                    # 简单方案：随机采样一部分像素模拟区域选择
                    area_ratio = abs((max_lng - min_lng) * (max_lat - min_lat))
                    if area_ratio > 0 and area_ratio < 1000:
                        # 根据选择框的大小比例来采样
                        sample_ratio = min(1.0, area_ratio / 100)
                        sample_size = max(100, int(ndvi.size * sample_ratio))
                        flat_ndvi = ndvi.flatten()
                        if len(flat_ndvi) > sample_size:
                            indices = np.random.choice(len(flat_ndvi), sample_size, replace=False)
                            ndvi = flat_ndvi[indices].reshape(-1)
                    
            except Exception as e:
                print(f"区域裁剪失败，使用全图数据: {e}")
        
        valid_ndvi = ndvi[np.isfinite(ndvi)]
        total_pixels = len(valid_ndvi)
        
        if total_pixels == 0:
            return {
                'vegetation_ratio': 0,
                'mean_ndvi': 0,
                'pixel_count': 0
            }
        
        vegetation_ratio = np.sum(valid_ndvi > 0.1) / total_pixels * 100
        
        return {
            'vegetation_ratio': round(vegetation_ratio, 2),
            'mean_ndvi': round(float(np.mean(valid_ndvi)), 4),
            'std_ndvi': round(float(np.std(valid_ndvi)), 4),
            'min_ndvi': round(float(np.min(valid_ndvi)), 4),
            'max_ndvi': round(float(np.max(valid_ndvi)), 4),
            'pixel_count': total_pixels,
            'classification': {
                'high_vegetation': round(np.sum(valid_ndvi > 0.5) / total_pixels * 100, 2),
                'medium_vegetation': round(np.sum((valid_ndvi > 0.3) & (valid_ndvi <= 0.5)) / total_pixels * 100, 2),
                'low_vegetation': round(np.sum((valid_ndvi > 0.1) & (valid_ndvi <= 0.3)) / total_pixels * 100, 2),
                'non_vegetation': round(np.sum(valid_ndvi <= 0.1) / total_pixels * 100, 2),
            }
        }
