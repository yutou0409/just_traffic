<template>
  <div class="ndvi-analysis">
    <el-row :gutter="20">
      <!-- 左侧：计算面板 -->
      <el-col :span="8">
        <div class="card">
          <div class="card-header">
            <h3>NDVI计算</h3>
          </div>
          
          <el-form label-position="top">
            <el-form-item label="选择影像文件">
              <el-select v-model="selectedFile" placeholder="请选择" style="width: 100%">
                <el-option v-for="file in files" :key="file.id" :label="file.original_name" :value="file.id" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="红色波段索引">
              <el-input-number v-model="redBand" :min="0" :max="10" style="width: 100%" />
            </el-form-item>
            
            <el-form-item label="近红外波段索引">
              <el-input-number v-model="nirBand" :min="0" :max="10" style="width: 100%" />
            </el-form-item>
            
            <el-button type="primary" size="large" :loading="calculating" @click="calculateNDVI" style="width: 100%">
              开始计算
            </el-button>
          </el-form>
          
          <!-- 结果统计 -->
          <div v-if="result" class="result-stats">
            <h4>计算结果</h4>
            <el-descriptions :column="1" border size="small">
              <el-descriptions-item label="植被覆盖率">
                <el-tag type="success">{{ result.vegetation_ratio }}%</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="NDVI均值">{{ result.mean_value?.toFixed(4) }}</el-descriptions-item>
              <el-descriptions-item label="NDVI标准差">{{ result.std_value?.toFixed(4) }}</el-descriptions-item>
              <el-descriptions-item label="最小值">{{ result.min_value?.toFixed(4) }}</el-descriptions-item>
              <el-descriptions-item label="最大值">{{ result.max_value?.toFixed(4) }}</el-descriptions-item>
            </el-descriptions>
            
            <div class="vegetation-bars">
              <div class="bar-item">
                <span>高植被</span>
                <el-progress :percentage="result.high_vegetation_ratio" color="#006400" />
              </div>
              <div class="bar-item">
                <span>中植被</span>
                <el-progress :percentage="result.medium_vegetation_ratio" color="#32CD32" />
              </div>
              <div class="bar-item">
                <span>低植被</span>
                <el-progress :percentage="result.low_vegetation_ratio" color="#ADFF2F" />
              </div>
              <div class="bar-item">
                <span>非植被</span>
                <el-progress :percentage="result.non_vegetation_ratio" color="#8B4513" />
              </div>
            </div>
          </div>
        </div>
      </el-col>
      
      <!-- 右侧：结果展示 -->
      <el-col :span="16">
        <div class="card">
          <div class="card-header">
            <h3>NDVI可视化</h3>
            <el-radio-group v-model="imageType" size="small">
              <el-radio-button label="colormap">彩色图</el-radio-button>
              <el-radio-button label="histogram">直方图</el-radio-button>
            </el-radio-group>
          </div>
          
          <div class="image-container" v-loading="calculating">
            <img v-if="result" :src="getImageUrl()" alt="NDVI结果" />
            <el-empty v-else description="请先计算NDVI" />
          </div>
        </div>
        
        <!-- 历史记录 -->
        <div class="card" style="margin-top: 20px;">
          <div class="card-header">
            <h3>历史记录</h3>
          </div>
          <el-table :data="history" stripe size="small">
            <el-table-column prop="source_file_name" label="源文件" />
            <el-table-column prop="vegetation_ratio" label="覆盖率">
              <template #default="{ row }">{{ row.vegetation_ratio }}%</template>
            </el-table-column>
            <el-table-column prop="mean_value" label="均值">
              <template #default="{ row }">{{ row.mean_value?.toFixed(3) }}</template>
            </el-table-column>
            <el-table-column prop="created_at" label="时间" width="180" />
            <el-table-column label="操作" width="100">
              <template #default="{ row }">
                <el-button type="primary" link @click="viewResult(row)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '@/api'

const route = useRoute()

const files = ref([])
const selectedFile = ref(null)
const redBand = ref(3)
const nirBand = ref(4)
const calculating = ref(false)
const result = ref(null)
const imageType = ref('colormap')
const history = ref([])

async function fetchFiles() {
  try {
    const res = await api.data.list({ file_type: 'tif' })
    if (res.code === 200) {
      files.value = res.data.results || res.data
      
      if (route.query.fileId) {
        selectedFile.value = parseInt(route.query.fileId)
      }
    }
  } catch (error) {
    console.error('Failed to fetch files:', error)
  }
}

async function fetchHistory() {
  try {
    const res = await api.vegetation.getNDVIList()
    if (res.code === 200) {
      history.value = res.data.results || res.data
    }
  } catch (error) {
    console.error('Failed to fetch history:', error)
  }
}

async function calculateNDVI() {
  if (!selectedFile.value) {
    ElMessage.warning('请选择影像文件')
    return
  }
  
  calculating.value = true
  try {
    const res = await api.vegetation.calculateNDVI({
      file_id: selectedFile.value,
      red_band: redBand.value,
      nir_band: nirBand.value
    })
    
    if (res.code === 200) {
      result.value = res.data
      ElMessage.success('NDVI计算完成')
      fetchHistory()
    } else {
      ElMessage.error(res.message || '计算失败')
    }
  } catch (error) {
    ElMessage.error('计算失败')
  } finally {
    calculating.value = false
  }
}

function getImageUrl() {
  if (!result.value) return ''
  const path = imageType.value === 'colormap' 
    ? result.value.colormap_image_path 
    : result.value.histogram_path
  return `/api/vegetation/ndvi/${result.value.id}/image/${imageType.value}/`
}

function viewResult(row) {
  result.value = row
}

onMounted(() => {
  fetchFiles()
  fetchHistory()
})
</script>

<style scoped lang="scss">
.result-stats {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
  
  h4 {
    margin-bottom: 15px;
    color: #303133;
  }
}

.vegetation-bars {
  margin-top: 15px;
  
  .bar-item {
    display: flex;
    align-items: center;
    margin-bottom: 10px;
    
    span {
      width: 60px;
      font-size: 13px;
      color: #606266;
    }
    
    .el-progress {
      flex: 1;
    }
  }
}

.image-container {
  min-height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  border-radius: 8px;
  
  img {
    max-width: 100%;
    max-height: 500px;
    border-radius: 8px;
  }
}
</style>
