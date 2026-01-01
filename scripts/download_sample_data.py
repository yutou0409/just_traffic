"""
下载示例遥感影像数据
"""
import os
import urllib.request
import zipfile

# 数据保存目录
DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw')
os.makedirs(DATA_DIR, exist_ok=True)

# 示例数据集列表 (公开免费的遥感数据)
SAMPLE_DATASETS = [
    {
        'name': 'landsat_sample.tif',
        'url': 'https://github.com/rasterio/rasterio/raw/main/tests/data/RGB.byte.tif',
        'description': 'Landsat RGB示例影像'
    },
    {
        'name': 'sentinel2_b4_red.tif',
        'url': 'https://github.com/rasterio/rasterio/raw/main/tests/data/float.tif',
        'description': 'Sentinel-2 红色波段示例'
    },
    {
        'name': 'dem_sample.tif',
        'url': 'https://github.com/rasterio/rasterio/raw/main/tests/data/shade.tif',
        'description': 'DEM地形示例'
    }
]

def download_file(url, filepath):
    """下载文件"""
    print(f"Downloading: {os.path.basename(filepath)}")
    try:
        urllib.request.urlretrieve(url, filepath)
        print(f"  [OK] Done: {filepath}")
        return True
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
        return False

def create_sample_multiband_tiff():
    """创建示例多波段TIFF用于NDVI计算"""
    import numpy as np
    try:
        from PIL import Image
        
        # 创建模拟的4波段遥感影像 (512x512)
        height, width = 512, 512
        
        # 模拟不同地物
        np.random.seed(42)
        
        # 蓝色波段 (B2)
        blue = np.random.randint(20, 80, (height, width), dtype=np.uint8)
        # 绿色波段 (B3)
        green = np.random.randint(30, 100, (height, width), dtype=np.uint8)
        # 红色波段 (B4)
        red = np.random.randint(40, 120, (height, width), dtype=np.uint8)
        # 近红外波段 (B8) - 植被区域值较高
        nir = np.random.randint(80, 200, (height, width), dtype=np.uint8)
        
        # 添加植被区域 (NDVI高的区域)
        for i in range(10):
            cx, cy = np.random.randint(50, 450, 2)
            radius = np.random.randint(30, 80)
            y, x = np.ogrid[:height, :width]
            mask = (x - cx)**2 + (y - cy)**2 <= radius**2
            
            # 植被区域: 红色低, 近红外高
            red[mask] = np.clip(red[mask] - 40, 10, 255)
            nir[mask] = np.clip(nir[mask] + 60, 0, 255)
            green[mask] = np.clip(green[mask] + 30, 0, 255)
        
        # 添加水体区域 (NDVI为负)
        for i in range(3):
            cx, cy = np.random.randint(100, 400, 2)
            rw, rh = np.random.randint(40, 100, 2)
            x1, x2 = max(0, cx-rw), min(width, cx+rw)
            y1, y2 = max(0, cy-rh), min(height, cy+rh)
            
            # 水体: 蓝色高, 近红外低
            blue[y1:y2, x1:x2] = np.clip(blue[y1:y2, x1:x2] + 50, 0, 255)
            nir[y1:y2, x1:x2] = np.clip(nir[y1:y2, x1:x2] - 60, 10, 255)
        
        # 保存为多波段PNG (用于演示)
        rgb = np.stack([red, green, blue], axis=-1)
        rgb_img = Image.fromarray(rgb, mode='RGB')
        rgb_path = os.path.join(DATA_DIR, 'sample_rgb.png')
        rgb_img.save(rgb_path)
        print(f"  [OK] RGB: {rgb_path}")
        
        # 保存各波段
        for name, data in [('red', red), ('green', green), ('blue', blue), ('nir', nir)]:
            band_path = os.path.join(DATA_DIR, f'sample_band_{name}.png')
            Image.fromarray(data, mode='L').save(band_path)
            print(f"  [OK] Band {name}: {band_path}")
        
        # 创建RGBA组合 (用于模拟多波段)
        rgba = np.stack([red, green, blue, nir], axis=-1)
        rgba_img = Image.fromarray(rgba, mode='RGBA')
        rgba_path = os.path.join(DATA_DIR, 'sample_multiband.png')
        rgba_img.save(rgba_path)
        print(f"  [OK] Multiband: {rgba_path}")
        
        return True
        
    except ImportError:
        print("  Need Pillow: pip install Pillow")
        return False
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
        return False

def main():
    print("=" * 50)
    print("遥感影像示例数据下载工具")
    print("=" * 50)
    print()
    
    # 下载示例数据
    print("[1/2] 下载公开示例数据...")
    for dataset in SAMPLE_DATASETS:
        filepath = os.path.join(DATA_DIR, dataset['name'])
        download_file(dataset['url'], filepath)
    
    print()
    print("[2/2] 创建模拟多波段遥感数据...")
    create_sample_multiband_tiff()
    
    print()
    print("=" * 50)
    print("下载完成！")
    print(f"数据保存在: {os.path.abspath(DATA_DIR)}")
    print()
    print("文件说明:")
    print("  - sample_rgb.png: RGB合成图像")
    print("  - sample_band_*.png: 各波段数据")
    print("  - sample_multiband.png: 4波段组合 (R,G,B,NIR)")
    print()
    print("使用说明:")
    print("  在系统中上传这些文件即可进行NDVI分析")
    print("  红色波段索引: 0, 近红外波段索引: 3")
    print("=" * 50)

if __name__ == '__main__':
    main()
