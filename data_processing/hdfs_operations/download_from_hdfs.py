"""
HDFS下载操作
"""
import os
import tempfile


class HDFSDownloader:
    """HDFS文件下载器"""
    
    def __init__(self, hdfs_url='http://localhost:9870', user='hadoop'):
        self.hdfs_url = hdfs_url
        self.user = user
        self.client = None
        self._init_client()
    
    def _init_client(self):
        """初始化HDFS客户端"""
        try:
            from hdfs import InsecureClient
            self.client = InsecureClient(self.hdfs_url, user=self.user)
        except ImportError:
            print("Warning: hdfs package not installed")
        except Exception as e:
            print(f"Warning: Failed to connect to HDFS: {e}")
    
    def download(self, remote_path, local_path=None):
        """
        从HDFS下载文件
        
        Args:
            remote_path: HDFS文件路径
            local_path: 本地保存路径（可选）
            
        Returns:
            本地文件路径
        """
        if local_path is None:
            # 创建临时文件
            suffix = os.path.splitext(remote_path)[1]
            fd, local_path = tempfile.mkstemp(suffix=suffix)
            os.close(fd)
        
        if self.client:
            try:
                self.client.download(remote_path, local_path, overwrite=True)
                print(f"Downloaded: {remote_path} -> {local_path}")
                return local_path
            except Exception as e:
                raise Exception(f"Download failed: {e}")
        else:
            raise Exception("HDFS client not available")
    
    def list_files(self, path):
        """
        列出HDFS目录中的文件
        
        Args:
            path: HDFS目录路径
            
        Returns:
            文件列表
        """
        if self.client:
            try:
                return self.client.list(path)
            except Exception as e:
                print(f"List failed: {e}")
                return []
        return []
    
    def file_exists(self, remote_path):
        """检查文件是否存在"""
        if self.client:
            try:
                return self.client.status(remote_path, strict=False) is not None
            except:
                return False
        return False
    
    def get_file_info(self, remote_path):
        """获取文件信息"""
        if self.client:
            try:
                return self.client.status(remote_path)
            except:
                return None
        return None


if __name__ == '__main__':
    downloader = HDFSDownloader()
    # downloader.download('/vegetation_data/file.tif', 'local_file.tif')
