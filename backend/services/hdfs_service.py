"""
HDFS操作服务
"""
import os
import tempfile
from django.conf import settings


class HDFSService:
    """HDFS文件操作服务"""
    
    def __init__(self):
        self.config = getattr(settings, 'HDFS_CONFIG', {})
        self.url = self.config.get('url', 'http://localhost:9870')
        self.user = self.config.get('user', 'hadoop')
        self.root_path = self.config.get('root_path', '/vegetation_data')
        self.client = None
        self._init_client()
    
    def _init_client(self):
        """初始化HDFS客户端"""
        try:
            from hdfs import InsecureClient
            self.client = InsecureClient(self.url, user=self.user)
        except ImportError:
            print("Warning: hdfs package not installed. HDFS operations will be simulated.")
        except Exception as e:
            print(f"Warning: Failed to connect to HDFS: {e}")
    
    def upload_file(self, local_path, remote_name):
        """
        上传文件到HDFS
        
        Args:
            local_path: 本地文件路径
            remote_name: 远程文件名
            
        Returns:
            HDFS文件路径
        """
        if not os.path.exists(local_path):
            raise FileNotFoundError(f"Local file not found: {local_path}")
        
        remote_path = f"{self.root_path}/{remote_name}"
        
        if self.client:
            try:
                # 确保目录存在
                self.client.makedirs(self.root_path)
                # 上传文件
                self.client.upload(remote_path, local_path, overwrite=True)
                return remote_path
            except Exception as e:
                print(f"HDFS upload failed: {e}, using local storage")
                return None
        else:
            # 模拟HDFS存储（实际存储在本地）
            print(f"Simulating HDFS upload: {local_path} -> {remote_path}")
            return remote_path
    
    def download_file(self, remote_path):
        """
        从HDFS下载文件
        
        Args:
            remote_path: HDFS文件路径
            
        Returns:
            本地临时文件路径
        """
        if self.client:
            try:
                # 创建临时文件
                fd, local_path = tempfile.mkstemp()
                os.close(fd)
                
                # 下载文件
                self.client.download(remote_path, local_path, overwrite=True)
                return local_path
            except Exception as e:
                raise Exception(f"HDFS download failed: {e}")
        else:
            raise Exception("HDFS client not available")
    
    def delete_file(self, remote_path):
        """
        删除HDFS文件
        
        Args:
            remote_path: HDFS文件路径
        """
        if self.client:
            try:
                self.client.delete(remote_path)
            except Exception as e:
                print(f"HDFS delete failed: {e}")
    
    def list_files(self, path=None):
        """
        列出HDFS目录中的文件
        
        Args:
            path: 目录路径，默认为根路径
            
        Returns:
            文件列表
        """
        path = path or self.root_path
        
        if self.client:
            try:
                return self.client.list(path)
            except Exception as e:
                print(f"HDFS list failed: {e}")
                return []
        else:
            return []
    
    def file_exists(self, remote_path):
        """
        检查HDFS文件是否存在
        
        Args:
            remote_path: HDFS文件路径
            
        Returns:
            是否存在
        """
        if self.client:
            try:
                return self.client.status(remote_path, strict=False) is not None
            except Exception:
                return False
        return False
    
    def get_file_info(self, remote_path):
        """
        获取HDFS文件信息
        
        Args:
            remote_path: HDFS文件路径
            
        Returns:
            文件信息字典
        """
        if self.client:
            try:
                return self.client.status(remote_path)
            except Exception as e:
                return None
        return None
