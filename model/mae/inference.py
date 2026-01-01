"""
MAE模型推理脚本
"""
import os
import numpy as np
import torch
from PIL import Image
from torchvision import transforms


class MAEInference:
    """MAE推理类"""
    
    def __init__(self, model=None, device=None):
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = model
        self.img_size = 224
        self.patch_size = 16
        
        self.transform = transforms.Compose([
            transforms.Resize((self.img_size, self.img_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        self.denormalize = transforms.Normalize(
            mean=[-0.485/0.229, -0.456/0.224, -0.406/0.225],
            std=[1/0.229, 1/0.224, 1/0.225]
        )
    
    def load_image(self, image_path):
        """加载并预处理图像"""
        if image_path.lower().endswith(('.tif', '.tiff')):
            try:
                import rasterio
                with rasterio.open(image_path) as src:
                    data = src.read()[:3]  # 取前3个波段
                    data = np.transpose(data, (1, 2, 0))
                    data = ((data - data.min()) / (data.max() - data.min()) * 255).astype(np.uint8)
                    image = Image.fromarray(data)
            except:
                image = Image.open(image_path).convert('RGB')
        else:
            image = Image.open(image_path).convert('RGB')
        
        return image
    
    def preprocess(self, image):
        """预处理图像"""
        if isinstance(image, str):
            image = self.load_image(image)
        
        # 保存原始图像用于对比
        original = image.resize((self.img_size, self.img_size), Image.LANCZOS)
        
        # 转换为tensor
        x = self.transform(image)
        x = x.unsqueeze(0).to(self.device)
        
        return x, np.array(original)
    
    def create_mask_visualization(self, original, mask, patch_size=16):
        """创建遮罩可视化"""
        masked = original.copy()
        num_patches = self.img_size // patch_size
        
        mask_flat = mask.cpu().numpy().flatten()
        
        for i, m in enumerate(mask_flat):
            if m == 1:  # 被遮罩的patch
                row = i // num_patches
                col = i % num_patches
                y1, y2 = row * patch_size, (row + 1) * patch_size
                x1, x2 = col * patch_size, (col + 1) * patch_size
                masked[y1:y2, x1:x2] = 128
        
        return masked
    
    def reconstruct_image(self, pred, mask, original, patch_size=16):
        """重建图像"""
        reconstructed = original.copy()
        num_patches = self.img_size // patch_size
        
        pred = pred.cpu().detach().numpy()
        mask_flat = mask.cpu().numpy().flatten()
        
        for i, m in enumerate(mask_flat):
            if m == 1:  # 重建被遮罩的patch
                row = i // num_patches
                col = i % num_patches
                y1, y2 = row * patch_size, (row + 1) * patch_size
                x1, x2 = col * patch_size, (col + 1) * patch_size
                
                # 获取预测的patch
                patch_pred = pred[0, i].reshape(patch_size, patch_size, 3)
                patch_pred = np.clip(patch_pred * 255, 0, 255).astype(np.uint8)
                
                reconstructed[y1:y2, x1:x2] = patch_pred
        
        return reconstructed
    
    def run(self, image_path, mask_ratio=0.75):
        """执行推理"""
        # 预处理
        x, original = self.preprocess(image_path)
        
        # 推理
        with torch.no_grad():
            if self.model is not None:
                pred, mask = self.model(x, mask_ratio)
            else:
                # 模拟推理
                return self._simulate_inference(original, mask_ratio)
        
        # 创建遮罩可视化
        masked = self.create_mask_visualization(original, mask)
        
        # 重建图像
        reconstructed = self.reconstruct_image(pred, mask, original)
        
        # 计算质量指标
        mse, psnr, ssim = self.compute_metrics(original, reconstructed)
        
        return {
            'original': original,
            'masked': masked,
            'reconstructed': reconstructed,
            'mse': mse,
            'psnr': psnr,
            'ssim': ssim
        }
    
    def _simulate_inference(self, original, mask_ratio):
        """模拟推理（当模型不可用时）"""
        num_patches = (self.img_size // self.patch_size) ** 2
        num_mask = int(num_patches * mask_ratio)
        
        mask_indices = np.random.choice(num_patches, num_mask, replace=False)
        
        masked = original.copy()
        reconstructed = original.copy()
        
        for idx in mask_indices:
            row = idx // (self.img_size // self.patch_size)
            col = idx % (self.img_size // self.patch_size)
            y1 = row * self.patch_size
            y2 = (row + 1) * self.patch_size
            x1 = col * self.patch_size
            x2 = (col + 1) * self.patch_size
            
            masked[y1:y2, x1:x2] = 128
            
            # 简单插值重建
            neighbors = []
            for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ny, nx = row + dy, col + dx
                if 0 <= ny < self.img_size // self.patch_size and \
                   0 <= nx < self.img_size // self.patch_size:
                    ny1, ny2 = ny * self.patch_size, (ny + 1) * self.patch_size
                    nx1, nx2 = nx * self.patch_size, (nx + 1) * self.patch_size
                    neighbors.append(original[ny1:ny2, nx1:nx2])
            
            if neighbors:
                reconstructed[y1:y2, x1:x2] = np.mean(neighbors, axis=0).astype(np.uint8)
        
        mse, psnr, ssim = self.compute_metrics(original, reconstructed)
        
        return {
            'original': original,
            'masked': masked,
            'reconstructed': reconstructed,
            'mse': mse,
            'psnr': psnr,
            'ssim': ssim
        }
    
    def compute_metrics(self, original, reconstructed):
        """计算图像质量指标"""
        orig = original.astype(np.float64)
        recon = reconstructed.astype(np.float64)
        
        mse = np.mean((orig - recon) ** 2)
        
        if mse == 0:
            psnr = float('inf')
        else:
            psnr = 20 * np.log10(255.0 / np.sqrt(mse))
        
        # 简化的SSIM计算
        c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
        
        mu1 = np.mean(orig)
        mu2 = np.mean(recon)
        sigma1_sq = np.var(orig)
        sigma2_sq = np.var(recon)
        sigma12 = np.cov(orig.flatten(), recon.flatten())[0, 1]
        
        ssim = ((2 * mu1 * mu2 + c1) * (2 * sigma12 + c2)) / \
               ((mu1 ** 2 + mu2 ** 2 + c1) * (sigma1_sq + sigma2_sq + c2))
        
        return float(mse), float(psnr), float(ssim)


if __name__ == '__main__':
    inference = MAEInference()
    # result = inference.run('test_image.jpg', mask_ratio=0.75)
    print("MAE Inference module ready")
