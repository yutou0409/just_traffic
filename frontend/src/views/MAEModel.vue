<template>
  <div class="mae-model">
    <el-row :gutter="20">
      <!-- 左侧：推理设置 -->
      <el-col :span="8">
        <div class="card">
          <div class="card-header">
            <h3>MAE图像重建</h3>
          </div>
          
          <el-form label-position="top">
            <el-form-item label="选择影像文件">
              <el-select v-model="selectedFile" placeholder="请选择" style="width: 100%">
                <el-option v-for="file in files" :key="file.id" :label="file.original_name" :value="file.id" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="遮罩比例">
              <el-slider v-model="maskRatio" :min="10" :max="90" :step="5" show-input />
              <p class="tip">遮罩比例越高，重建难度越大</p>
            </el-form-item>
            
            <el-button type="primary" size="large" :loading="processing" @click="runInference" style="width: 100%">
              开始推理
            </el-button>
          </el-form>
          
          <!-- 评估指标 -->
          <div v-if="result" class="metrics">
            <h4>重建质量评估</h4>
            <el-descriptions :column="1" border size="small">
              <el-descriptions-item label="MSE (均方误差)">
                {{ result.mse?.toFixed(4) }}
              </el-descriptions-item>
              <el-descriptions-item label="PSNR (峰值信噪比)">
                {{ result.psnr?.toFixed(2) }} dB
              </el-descriptions-item>
              <el-descriptions-item label="SSIM (结构相似性)">
                {{ result.ssim?.toFixed(4) }}
              </el-descriptions-item>
              <el-descriptions-item label="处理时间">
                {{ result.processing_time?.toFixed(2) }} 秒
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </div>
        
        <!-- 模型信息 -->
        <div class="card" style="margin-top: 20px;">
          <div class="card-header">
            <h3>模型信息</h3>
          </div>
          <el-descriptions :column="1" size="small">
            <el-descriptions-item label="模型名称">MAE ViT-Base</el-descriptions-item>
            <el-descriptions-item label="输入尺寸">224 × 224</el-descriptions-item>
            <el-descriptions-item label="Patch大小">16 × 16</el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag type="success">已加载</el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </el-col>
      
      <!-- 右侧：结果对比 -->
      <el-col :span="16">
        <div class="card">
          <div class="card-header">
            <h3>重建结果对比</h3>
          </div>
          
          <div class="comparison" v-loading="processing">
            <div v-if="result" class="image-grid">
              <div class="image-item">
                <h4>原始图像</h4>
                <img :src="getImageUrl('original')" alt="原始图像" />
              </div>
              <div class="image-item">
                <h4>遮罩图像 ({{ maskRatio }}%)</h4>
                <img :src="getImageUrl('masked')" alt="遮罩图像" />
              </div>
              <div class="image-item">
                <h4>重建图像</h4>
                <img :src="getImageUrl('reconstructed')" alt="重建图像" />
              </div>
            </div>
            <el-empty v-else description="请选择文件并运行推理" />
          </div>
        </div>
        
        <!-- 对比大图 -->
        <div v-if="result" class="card" style="margin-top: 20px;">
          <div class="card-header">
            <h3>完整对比图</h3>
          </div>
          <div class="full-comparison">
            <img :src="getImageUrl('comparison')" alt="对比图" />
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const files = ref([])
const selectedFile = ref(null)
const maskRatio = ref(75)
const processing = ref(false)
const result = ref(null)

async function fetchFiles() {
  try {
    const res = await api.data.list()
    if (res.code === 200) {
      files.value = res.data.results || res.data
    }
  } catch (error) {
    console.error('Failed to fetch files:', error)
  }
}

async function runInference() {
  if (!selectedFile.value) {
    ElMessage.warning('请选择影像文件')
    return
  }
  
  processing.value = true
  try {
    const res = await api.model.runInference({
      file_id: selectedFile.value,
      mask_ratio: maskRatio.value / 100
    })
    
    if (res.code === 200) {
      result.value = res.data
      ElMessage.success('MAE推理完成')
    } else {
      ElMessage.error(res.message || '推理失败')
    }
  } catch (error) {
    ElMessage.error('推理失败')
  } finally {
    processing.value = false
  }
}

function getImageUrl(type) {
  if (!result.value) return ''
  return `/api/model/mae/results/${result.value.id}/image/${type}/`
}

onMounted(fetchFiles)
</script>

<style scoped lang="scss">
.tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

.metrics {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
  
  h4 {
    margin-bottom: 15px;
    color: #303133;
  }
}

.image-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
  
  .image-item {
    text-align: center;
    
    h4 {
      font-size: 14px;
      color: #606266;
      margin-bottom: 10px;
    }
    
    img {
      width: 100%;
      border-radius: 8px;
      border: 1px solid #ebeef5;
    }
  }
}

.full-comparison {
  text-align: center;
  
  img {
    max-width: 100%;
    border-radius: 8px;
  }
}
</style>
