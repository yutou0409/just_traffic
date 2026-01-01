"""
植被分类器
"""
import numpy as np


class VegetationClassifier:
    """植被分类器"""
    
    # 默认分类阈值
    DEFAULT_THRESHOLDS = {
        'water': (-1.0, -0.1),      # 水体
        'bare_soil': (-0.1, 0.1),   # 裸土
        'low_veg': (0.1, 0.3),      # 低植被
        'medium_veg': (0.3, 0.5),   # 中植被
        'high_veg': (0.5, 1.0),     # 高植被
    }
    
    # 分类颜色
    CLASS_COLORS = {
        'water': '#0000FF',
        'bare_soil': '#8B4513',
        'low_veg': '#ADFF2F',
        'medium_veg': '#32CD32',
        'high_veg': '#006400',
    }
    
    CLASS_NAMES_CN = {
        'water': '水体',
        'bare_soil': '裸土/建筑',
        'low_veg': '低植被',
        'medium_veg': '中等植被',
        'high_veg': '高植被',
    }
    
    def __init__(self, thresholds=None):
        self.thresholds = thresholds or self.DEFAULT_THRESHOLDS
    
    def classify(self, ndvi):
        """
        对NDVI进行植被分类
        
        Args:
            ndvi: NDVI数组
            
        Returns:
            分类结果和统计信息
        """
        # 创建分类结果数组
        classification = np.zeros_like(ndvi, dtype=np.int8)
        
        for i, (class_name, (low, high)) in enumerate(self.thresholds.items()):
            mask = (ndvi >= low) & (ndvi < high)
            classification[mask] = i + 1
        
        # 统计
        total_valid = np.sum(np.isfinite(ndvi))
        stats = {}
        
        for i, class_name in enumerate(self.thresholds.keys()):
            count = np.sum(classification == i + 1)
            percentage = count / total_valid * 100 if total_valid > 0 else 0
            stats[class_name] = {
                'count': int(count),
                'percentage': round(percentage, 2),
                'name_cn': self.CLASS_NAMES_CN.get(class_name, class_name),
                'color': self.CLASS_COLORS.get(class_name, '#000000')
            }
        
        return classification, stats
    
    def get_vegetation_coverage(self, ndvi, threshold=0.1):
        """
        计算植被覆盖率
        
        Args:
            ndvi: NDVI数组
            threshold: 植被阈值
            
        Returns:
            植被覆盖率百分比
        """
        valid = np.isfinite(ndvi)
        if not valid.any():
            return 0.0
        
        vegetation = ndvi[valid] > threshold
        return float(np.sum(vegetation) / np.sum(valid) * 100)
    
    def get_summary(self, ndvi):
        """
        获取植被覆盖摘要
        
        Args:
            ndvi: NDVI数组
            
        Returns:
            摘要字典
        """
        _, stats = self.classify(ndvi)
        
        vegetation_ratio = sum(
            stats[k]['percentage'] for k in ['low_veg', 'medium_veg', 'high_veg']
            if k in stats
        )
        
        return {
            'vegetation_coverage': round(vegetation_ratio, 2),
            'high_quality_vegetation': stats.get('high_veg', {}).get('percentage', 0),
            'classification': stats,
            'ndvi_mean': float(np.nanmean(ndvi)),
            'ndvi_std': float(np.nanstd(ndvi)),
        }


if __name__ == '__main__':
    classifier = VegetationClassifier()
    # 示例
    # ndvi = np.random.uniform(-1, 1, (100, 100))
    # classification, stats = classifier.classify(ndvi)
