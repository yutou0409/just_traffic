<template>
  <div class="reports">
    <el-row :gutter="20">
      <!-- 左侧：生成报告 -->
      <el-col :span="8">
        <div class="card">
          <div class="card-header">
            <h3>生成分析报告</h3>
          </div>
          
          <el-form label-position="top">
            <el-form-item label="报告标题">
              <el-input v-model="form.title" placeholder="请输入报告标题" />
            </el-form-item>
            
            <el-form-item label="选择分析">
              <el-select v-model="form.analysis_id" placeholder="请选择分析" style="width: 100%">
                <el-option v-for="item in analyses" :key="item.id" :label="item.name" :value="item.id" />
              </el-select>
            </el-form-item>
            
            <el-form-item label="报告格式">
              <el-radio-group v-model="form.format">
                <el-radio-button label="pdf">PDF</el-radio-button>
                <el-radio-button label="docx">Word</el-radio-button>
                <el-radio-button label="html">HTML</el-radio-button>
              </el-radio-group>
            </el-form-item>
            
            <el-form-item label="报告内容">
              <el-checkbox v-model="form.include_charts">包含图表</el-checkbox>
              <el-checkbox v-model="form.include_maps">包含地图</el-checkbox>
              <el-checkbox v-model="form.include_statistics">包含统计</el-checkbox>
            </el-form-item>
            
            <el-form-item label="补充说明">
              <el-input v-model="form.custom_content" type="textarea" :rows="4" 
                        placeholder="输入自定义内容（可选）" />
            </el-form-item>
            
            <el-button type="primary" size="large" :loading="generating" @click="generateReport" style="width: 100%">
              生成报告
            </el-button>
          </el-form>
        </div>
      </el-col>
      
      <!-- 右侧：报告列表 -->
      <el-col :span="16">
        <div class="card">
          <div class="card-header">
            <h3>报告列表</h3>
            <el-button type="primary" size="small" @click="fetchReports">
              <el-icon><Refresh /></el-icon> 刷新
            </el-button>
          </div>
          
          <el-table :data="reports" v-loading="loading" stripe>
            <el-table-column prop="title" label="标题" min-width="200" />
            <el-table-column prop="analysis_name" label="关联分析" width="150" />
            <el-table-column prop="format_display" label="格式" width="80">
              <template #default="{ row }">
                <el-tag :type="getFormatType(row.format)">{{ row.format.toUpperCase() }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="status_display" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)">{{ row.status_display }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="生成时间" width="180" />
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="{ row }">
                <el-button v-if="row.status === 'ready'" type="primary" size="small" @click="downloadReport(row)">
                  <el-icon><Download /></el-icon> 下载
                </el-button>
                <el-button v-else-if="row.status === 'generating'" type="info" size="small" disabled>
                  生成中...
                </el-button>
                <el-button v-else type="danger" size="small" disabled>
                  失败
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
        
        <!-- 报告预览 -->
        <div v-if="previewReport" class="card" style="margin-top: 20px;">
          <div class="card-header">
            <h3>报告预览</h3>
            <el-button type="text" @click="previewReport = null">关闭</el-button>
          </div>
          <div class="preview-container">
            <iframe v-if="previewReport.format === 'html'" :src="getReportUrl(previewReport)" />
            <el-empty v-else description="预览不可用，请下载查看" />
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const analyses = ref([])
const reports = ref([])
const loading = ref(false)
const generating = ref(false)
const previewReport = ref(null)

const form = reactive({
  title: '',
  analysis_id: null,
  format: 'pdf',
  include_charts: true,
  include_maps: true,
  include_statistics: true,
  custom_content: ''
})

function getFormatType(format) {
  const types = { pdf: 'danger', docx: 'primary', html: 'success' }
  return types[format] || 'info'
}

function getStatusType(status) {
  const types = { ready: 'success', generating: 'warning', failed: 'danger' }
  return types[status] || 'info'
}

async function fetchAnalyses() {
  try {
    const res = await api.vegetation.getAnalysisList()
    if (res.code === 200) {
      analyses.value = res.data.results || res.data
    }
  } catch (error) {
    console.error('Failed to fetch analyses:', error)
  }
}

async function fetchReports() {
  loading.value = true
  try {
    const res = await api.vegetation.getReports()
    if (res.code === 200) {
      reports.value = res.data.results || res.data
    }
  } finally {
    loading.value = false
  }
}

async function generateReport() {
  if (!form.title || !form.analysis_id) {
    ElMessage.warning('请填写报告标题并选择分析')
    return
  }
  
  generating.value = true
  try {
    const res = await api.vegetation.generateReport(form)
    if (res.code === 200) {
      ElMessage.success('报告生成成功')
      fetchReports()
      // 重置表单
      form.title = ''
      form.analysis_id = null
      form.custom_content = ''
    } else {
      ElMessage.error(res.message || '生成失败')
    }
  } catch (error) {
    ElMessage.error('生成失败')
  } finally {
    generating.value = false
  }
}

function downloadReport(report) {
  window.open(`/api/vegetation/reports/${report.id}/download/`, '_blank')
}

function getReportUrl(report) {
  return `/api/vegetation/reports/${report.id}/download/`
}

onMounted(() => {
  fetchAnalyses()
  fetchReports()
})
</script>

<style scoped lang="scss">
.preview-container {
  height: 500px;
  
  iframe {
    width: 100%;
    height: 100%;
    border: 1px solid #ebeef5;
    border-radius: 8px;
  }
}
</style>
