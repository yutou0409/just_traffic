<template>
  <div class="data-management">
    <div class="card">
      <div class="card-header">
        <h3>数据文件管理</h3>
        <div>
          <el-button type="primary" @click="showUploadDialog = true">
            <el-icon><Upload /></el-icon> 上传文件
          </el-button>
          <el-button type="success" @click="handleExport" :disabled="!selectedFiles.length">
            <el-icon><Download /></el-icon> 导出选中
          </el-button>
        </div>
      </div>

      <el-table :data="files" v-loading="loading" @selection-change="handleSelectionChange" stripe>
        <el-table-column type="selection" width="55" />
        <el-table-column prop="original_name" label="文件名" min-width="200" />
        <el-table-column prop="file_type_display" label="类型" width="100" />
        <el-table-column prop="file_size_display" label="大小" width="100" />
        <el-table-column prop="status_display" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'completed' ? 'success' : 'warning'">
              {{ row.status_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="uploader_name" label="上传者" width="100" />
        <el-table-column prop="created_at" label="上传时间" width="180" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleAnalyze(row)">分析</el-button>
            <el-button type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination v-model:current-page="page" :page-size="20" :total="total" 
                     layout="total, prev, pager, next" @current-change="fetchFiles" />
    </div>

    <!-- 上传对话框 -->
    <el-dialog v-model="showUploadDialog" title="上传遥感影像" width="500px">
      <el-upload ref="uploadRef" drag :auto-upload="false" :limit="1" :on-change="handleFileChange"
                 accept=".tif,.tiff,.img,.geojson,.shp">
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">支持 .tif, .tiff, .img, .geojson, .shp 格式，最大500MB</div>
        </template>
      </el-upload>
      
      <el-input v-model="uploadDescription" type="textarea" placeholder="文件描述（可选）" 
                :rows="3" style="margin-top: 15px" />
      
      <el-progress v-if="uploadProgress > 0" :percentage="uploadProgress" style="margin-top: 15px" />
      
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpload" :loading="uploading">上传</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api'

const router = useRouter()

const files = ref([])
const loading = ref(false)
const page = ref(1)
const total = ref(0)
const selectedFiles = ref([])

const showUploadDialog = ref(false)
const uploadRef = ref()
const uploadFile = ref(null)
const uploadDescription = ref('')
const uploadProgress = ref(0)
const uploading = ref(false)

async function fetchFiles() {
  loading.value = true
  try {
    const res = await api.data.list({ page: page.value })
    if (res.code === 200) {
      files.value = res.data.results || res.data
      total.value = res.data.count || files.value.length
    }
  } finally {
    loading.value = false
  }
}

function handleSelectionChange(selection) {
  selectedFiles.value = selection
}

function handleFileChange(file) {
  uploadFile.value = file.raw
}

async function handleUpload() {
  if (!uploadFile.value) {
    ElMessage.warning('请选择文件')
    return
  }
  
  uploading.value = true
  uploadProgress.value = 0
  
  try {
    const res = await api.data.upload(uploadFile.value, progress => {
      uploadProgress.value = progress
    })
    
    if (res.code === 200) {
      ElMessage.success('上传成功')
      showUploadDialog.value = false
      uploadFile.value = null
      uploadDescription.value = ''
      uploadProgress.value = 0
      fetchFiles()
    }
  } catch (error) {
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}

async function handleExport() {
  try {
    const fileIds = selectedFiles.value.map(f => f.id)
    const res = await api.data.export(fileIds)
    if (res.code === 200) {
      ElMessage.success('导出任务已创建，请稍后下载')
    }
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

function handleAnalyze(row) {
  router.push({ path: '/ndvi', query: { fileId: row.id } })
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确定要删除这个文件吗？', '提示', { type: 'warning' })
  
  try {
    await api.data.delete(row.id)
    ElMessage.success('删除成功')
    fetchFiles()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

onMounted(fetchFiles)
</script>

<style scoped lang="scss">
.el-pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
