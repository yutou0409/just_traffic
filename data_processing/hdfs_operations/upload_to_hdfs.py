"""
HDFS上传操作
"""
import os


class HDFSUploader:
    """HDFS文件上传器"""
    
    def __init__(self, hdfs_url='http://localhost:9870', user='hadoop', root_path='/vegetation_data'):
        self.hdfs_url = hdfs_url
        self.user = user
        self.root_path = root_path
        self.client = None
        self._init_client()
    
    def _init_client(self):
        """初始化HDFS客户端"""
        try:
            from hdfs import InsecureClient
            self.client = InsecureClient(self.hdfs_url, user=self.user)
            # 确保根目录存在
            try:
                self.client.makedirs(self.root_path)
            except:
                pass
        except ImportError:
            print("Warning: hdfs package not installed")
        except Exception as e:
            print(f"Warning: Failed to connect to HDFS: {e}")
    
    def upload(self, local_path, remote_name=None, overwrite=True):
        """
        上传文件到HDFS
        
        Args:
            local_path: 本地文件路径
            remote_name: 远程文件名（可选）
            overwrite: 是否覆盖
            
        Returns:
            HDFS路径或None
        """
        if not os.path.exists(local_path):
            raise FileNotFoundError(f"File not found: {local_path}")
        
        if remote_name is None:
            remote_name = os.path.basename(local_path)
        
        remote_path = f"{self.root_path}/{remote_name}"
        
        if self.client:
            try:
                self.client.upload(remote_path, local_path, overwrite=overwrite)
                print(f"Uploaded: {local_path} -> {remote_path}")
                return remote_path
            except Exception as e:
                print(f"Upload failed: {e}")
                return None
        else:
            print(f"HDFS client not available, simulating upload: {remote_path}")
            return remote_path
    
    def upload_directory(self, local_dir, remote_dir=None):
        """
        上传整个目录到HDFS
        
        Args:
            local_dir: 本地目录
            remote_dir: 远程目录名
            
        Returns:
            上传结果列表
        """
        if not os.path.isdir(local_dir):
            raise NotADirectoryError(f"Not a directory: {local_dir}")
        
        if remote_dir is None:
            remote_dir = os.path.basename(local_dir)
        
        results = []
        for root, dirs, files in os.walk(local_dir):
            for file in files:
                local_path = os.path.join(root, file)
                rel_path = os.path.relpath(local_path, local_dir)
                remote_name = f"{remote_dir}/{rel_path}".replace('\\', '/')
                
                try:
                    result = self.upload(local_path, remote_name)
                    results.append({'file': local_path, 'remote': result, 'status': 'success'})
                except Exception as e:
                    results.append({'file': local_path, 'remote': None, 'status': 'failed', 'error': str(e)})
        
        return results


if __name__ == '__main__':
    uploader = HDFSUploader()
    # uploader.upload('local_file.tif')
