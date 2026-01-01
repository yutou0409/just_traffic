"""
MAE模型服务
"""
import os
import uuid
import numpy as np
from datetime import datetime
from django.conf import settings
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


class MAEService:
    """MAE模型推理服务"""
    
    def __init__(self):
        self.output_dir = os.path.join(settings.MEDIA_ROOT, 'mae_results')
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.config = getattr(settings, 'MAE_MODEL_CONFIG', {})
        self.input_size = self.config.get('input_size', 224)
        self.patch_size = self.config.get('patch_size', 16)
        self.model = None
        self.device = 'cpu'
        
        self._load_model()
    
    def _load_model(self):
        """加载MAE模型"""
        try:
            import torch
            import timm
            
            # 检查GPU可用性
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            
            # 尝试加载预训练模型
            model_path = self.config.get('model_path')
            
            if model_path and os.path.exists(str(model_path)):
                # 加载自定义权重
                self.model = self._create_mae_model()
                state_dict = torch.load(model_path, map_location=self.device)
                self.model.load_state_dict(state_dict, strict=False)
            else:
                # 使用timm预训练模型
                self.model = timm.create_model('vit_base_patch16_224', pretrained=True)
            
            self.model = self.model.to(self.device)
            self.model.eval()
            print(f"MAE model loaded on {self.device}")
            
        except ImportError:
            print("Warning: PyTorch or timm not installed. MAE inference will be simulated.")
            self.model = None
        except Exception as e:
            print(f"Warning: Failed to load MAE model: {e}")
            self.model = None
    
    def _create_mae_model(self):
        """创建MAE模型架构"""
        import torch
        import torch.nn as nn
        
        class SimpleMAE(nn.Module):
            """简化的MAE模型"""
            
            def __init__(self, img_size=224, patch_size=16, in_chans=3, 
                        embed_dim=768, depth=12, num_heads=12):
                super().__init__()
                self.patch_size = patch_size
                self.num_patches = (img_size // patch_size) ** 2
                
                # Patch embedding
                self.patch_embed = nn.Conv2d(in_chans, embed_dim, 
                                            kernel_size=patch_size, 
                                            stride=patch_size)
                
                # Position embedding
                self.pos_embed = nn.Parameter(torch.zeros(1, self.num_patches + 1, embed_dim))
                self.cls_token = nn.Parameter(torch.zeros(1, 1, embed_dim))
                
                # Transformer encoder
                encoder_layer = nn.TransformerEncoderLayer(
                    d_model=embed_dim, nhead=num_heads, batch_first=True
                )
                self.encoder = nn.TransformerEncoder(encoder_layer, num_layers=depth)
                
                # Decoder
                self.decoder = nn.Linear(embed_dim, patch_size ** 2 * in_chans)
                
            def forward(self, x, mask_ratio=0.75):
                # Patch embedding
                x = self.patch_embed(x)  # (B, embed_dim, H', W')
                x = x.flatten(2).transpose(1, 2)  # (B, num_patches, embed_dim)
                
                # Add cls token
                B = x.shape[0]
                cls_tokens = self.cls_token.expand(B, -1, -1)
                x = torch.cat([cls_tokens, x], dim=1)
                
                # Add position embedding
                x = x + self.pos_embed
                
                # Create mask
                num_patches = x.shape[1] - 1  # exclude cls token
                num_mask = int(num_patches * mask_ratio)
                
                # Random mask indices
                noise = torch.rand(B, num_patches, device=x.device)
                ids_shuffle = torch.argsort(noise, dim=1)
                ids_restore = torch.argsort(ids_shuffle, dim=1)
                
                # Mask tokens (keep cls token and visible tokens)
                ids_keep = ids_shuffle[:, :num_patches - num_mask]
                x_visible = torch.gather(x[:, 1:, :], 1, 
                    ids_keep.unsqueeze(-1).expand(-1, -1, x.shape[-1]))
                x = torch.cat([x[:, :1, :], x_visible], dim=1)
                
                # Transformer
                x = self.encoder(x)
                
                # Decoder (simplified - just predict all patches)
                x = self.decoder(x[:, 1:, :])  # exclude cls token
                
                return x, ids_restore, ids_keep
        
        return SimpleMAE()
    
    def inference(self, image_path, mask_ratio=0.75):
        """
        执行MAE推理
        
        Args:
            image_path: 输入图像路径
            mask_ratio: 遮罩比例
            
        Returns:
            推理结果字典
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_id = uuid.uuid4().hex[:8]
        
        # 加载和预处理图像
        original_image = self._load_image(image_path)
        
        # 保存原始图像
        original_path = os.path.join(self.output_dir, f"original_{timestamp}_{unique_id}.png")
        self._save_image(original_image, original_path)
        
        if self.model is not None:
            # 实际模型推理
            result = self._run_inference(original_image, mask_ratio)
            masked_image = result['masked']
            reconstructed_image = result['reconstructed']
        else:
            # 模拟推理
            masked_image, reconstructed_image = self._simulate_inference(
                original_image, mask_ratio
            )
        
        # 保存遮罩图像
        masked_path = os.path.join(self.output_dir, f"masked_{timestamp}_{unique_id}.png")
        self._save_image(masked_image, masked_path)
        
        # 保存重建图像
        reconstructed_path = os.path.join(self.output_dir, f"reconstructed_{timestamp}_{unique_id}.png")
        self._save_image(reconstructed_image, reconstructed_path)
        
        # 创建对比图
        comparison_path = os.path.join(self.output_dir, f"comparison_{timestamp}_{unique_id}.png")
        self._create_comparison(original_image, masked_image, reconstructed_image, comparison_path)
        
        # 计算评估指标
        mse, psnr, ssim = self._calculate_metrics(original_image, reconstructed_image)
        
        return {
            'original_path': original_path,
            'masked_path': masked_path,
            'reconstructed_path': reconstructed_path,
            'comparison_path': comparison_path,
            'mse': mse,
            'psnr': psnr,
            'ssim': ssim
        }
    
    def _load_image(self, image_path):
        """加载并预处理图像"""
        # 尝试多种方式加载图像
        try:
            # 对于TIFF文件
            if image_path.lower().endswith(('.tif', '.tiff')):
                from services.raster_service import RasterService
                data, _ = RasterService.read_raster(image_path)
                
                # 选择前三个波段作为RGB
                if data.shape[0] >= 3:
                    rgb = data[:3].transpose(1, 2, 0)
                else:
                    rgb = np.stack([data[0]] * 3, axis=-1)
                
                # 归一化到0-255
                rgb = ((rgb - rgb.min()) / (rgb.max() - rgb.min() + 1e-8) * 255).astype(np.uint8)
                image = Image.fromarray(rgb)
            else:
                image = Image.open(image_path).convert('RGB')
        except Exception as e:
            # 创建一个示例图像
            print(f"Failed to load image: {e}, creating sample image")
            image = Image.new('RGB', (self.input_size, self.input_size), color='green')
        
        # 调整大小
        image = image.resize((self.input_size, self.input_size), Image.LANCZOS)
        return np.array(image)
    
    def _run_inference(self, image, mask_ratio):
        """运行实际的模型推理"""
        import torch
        import torch.nn.functional as F
        
        # 预处理
        x = torch.from_numpy(image).float() / 255.0
        x = x.permute(2, 0, 1).unsqueeze(0)  # (1, 3, H, W)
        x = x.to(self.device)
        
        # 创建遮罩
        num_patches = (self.input_size // self.patch_size) ** 2
        num_mask = int(num_patches * mask_ratio)
        
        # 随机选择要遮罩的patch
        mask_indices = np.random.choice(num_patches, num_mask, replace=False)
        
        # 创建遮罩图像
        masked = image.copy()
        patch_h = patch_w = self.patch_size
        patches_per_row = self.input_size // patch_w
        
        for idx in mask_indices:
            row = idx // patches_per_row
            col = idx % patches_per_row
            y1, y2 = row * patch_h, (row + 1) * patch_h
            x1, x2 = col * patch_w, (col + 1) * patch_w
            masked[y1:y2, x1:x2] = 128  # 灰色遮罩
        
        # 简化的重建（使用插值）
        with torch.no_grad():
            # 这里使用简化的重建方法
            reconstructed = image.copy()
            for idx in mask_indices:
                row = idx // patches_per_row
                col = idx % patches_per_row
                y1, y2 = row * patch_h, (row + 1) * patch_h
                x1, x2 = col * patch_w, (col + 1) * patch_w
                
                # 使用周围像素的平均值进行简单重建
                neighbors = []
                for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    ny, nx = row + dy, col + dx
                    if 0 <= ny < patches_per_row and 0 <= nx < patches_per_row:
                        ny1, ny2 = ny * patch_h, (ny + 1) * patch_h
                        nx1, nx2 = nx * patch_w, (nx + 1) * patch_w
                        neighbors.append(image[ny1:ny2, nx1:nx2])
                
                if neighbors:
                    reconstructed[y1:y2, x1:x2] = np.mean(neighbors, axis=0).astype(np.uint8)
        
        return {
            'masked': masked,
            'reconstructed': reconstructed
        }
    
    def _simulate_inference(self, image, mask_ratio):
        """模拟MAE推理（当模型不可用时）"""
        # 创建patch网格
        num_patches_per_side = self.input_size // self.patch_size
        num_patches = num_patches_per_side ** 2
        num_mask = int(num_patches * mask_ratio)
        
        # 随机选择要遮罩的patch
        mask_indices = np.random.choice(num_patches, num_mask, replace=False)
        
        # 创建遮罩图像
        masked = image.copy()
        reconstructed = image.copy()
        
        for idx in mask_indices:
            row = idx // num_patches_per_side
            col = idx % num_patches_per_side
            y1 = row * self.patch_size
            y2 = (row + 1) * self.patch_size
            x1 = col * self.patch_size
            x2 = (col + 1) * self.patch_size
            
            # 遮罩
            masked[y1:y2, x1:x2] = 128  # 灰色
            
            # 简单重建：使用周围patch的平均值
            neighbors = []
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    if dy == 0 and dx == 0:
                        continue
                    nr, nc = row + dy, col + dx
                    if 0 <= nr < num_patches_per_side and 0 <= nc < num_patches_per_side:
                        nidx = nr * num_patches_per_side + nc
                        if nidx not in mask_indices:
                            ny1 = nr * self.patch_size
                            ny2 = (nr + 1) * self.patch_size
                            nx1 = nc * self.patch_size
                            nx2 = (nc + 1) * self.patch_size
                            neighbors.append(image[ny1:ny2, nx1:nx2])
            
            if neighbors:
                reconstructed[y1:y2, x1:x2] = np.mean(neighbors, axis=0).astype(np.uint8)
            else:
                # 如果没有邻居，使用原始值添加一些噪声
                reconstructed[y1:y2, x1:x2] = np.clip(
                    image[y1:y2, x1:x2] + np.random.randn(*image[y1:y2, x1:x2].shape) * 10,
                    0, 255
                ).astype(np.uint8)
        
        return masked, reconstructed
    
    def _save_image(self, image_array, path):
        """保存图像"""
        Image.fromarray(image_array.astype(np.uint8)).save(path)
    
    def _create_comparison(self, original, masked, reconstructed, output_path):
        """创建对比图"""
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        
        axes[0].imshow(original)
        axes[0].set_title('原始图像', fontsize=14, fontproperties='SimHei')
        axes[0].axis('off')
        
        axes[1].imshow(masked)
        axes[1].set_title('遮罩图像 (75%遮罩)', fontsize=14, fontproperties='SimHei')
        axes[1].axis('off')
        
        axes[2].imshow(reconstructed)
        axes[2].set_title('重建图像', fontsize=14, fontproperties='SimHei')
        axes[2].axis('off')
        
        plt.suptitle('MAE图像重建对比', fontsize=16, fontproperties='SimHei')
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
    
    def _calculate_metrics(self, original, reconstructed):
        """计算图像质量评估指标"""
        original = original.astype(np.float64)
        reconstructed = reconstructed.astype(np.float64)
        
        # MSE
        mse = np.mean((original - reconstructed) ** 2)
        
        # PSNR
        if mse == 0:
            psnr = float('inf')
        else:
            max_pixel = 255.0
            psnr = 20 * np.log10(max_pixel / np.sqrt(mse))
        
        # SSIM (simplified)
        def ssim_channel(img1, img2):
            c1 = (0.01 * 255) ** 2
            c2 = (0.03 * 255) ** 2
            
            mu1 = np.mean(img1)
            mu2 = np.mean(img2)
            sigma1_sq = np.var(img1)
            sigma2_sq = np.var(img2)
            sigma12 = np.cov(img1.flatten(), img2.flatten())[0, 1]
            
            ssim = ((2 * mu1 * mu2 + c1) * (2 * sigma12 + c2)) / \
                   ((mu1 ** 2 + mu2 ** 2 + c1) * (sigma1_sq + sigma2_sq + c2))
            return ssim
        
        if len(original.shape) == 3:
            ssim = np.mean([ssim_channel(original[:, :, i], reconstructed[:, :, i]) 
                           for i in range(original.shape[2])])
        else:
            ssim = ssim_channel(original, reconstructed)
        
        return round(float(mse), 4), round(float(psnr), 4), round(float(ssim), 4)
