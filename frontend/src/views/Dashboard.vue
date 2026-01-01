<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon green"><el-icon><TrendCharts /></el-icon></div>
          <div class="stat-info">
            <h4>{{ stats.vegetation_ratio || 0 }}%</h4>
            <p>植被覆盖率</p>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon blue"><el-icon><Files /></el-icon></div>
          <div class="stat-info">
            <h4>{{ stats.total_files || 0 }}</h4>
            <p>数据文件</p>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon orange"><el-icon><DataAnalysis /></el-icon></div>
          <div class="stat-info">
            <h4>{{ stats.analysis_count || 0 }}</h4>
            <p>分析任务</p>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon red"><el-icon><User /></el-icon></div>
          <div class="stat-info">
            <h4>{{ stats.active_users || 0 }}</h4>
            <p>活跃用户</p>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <!-- 植被分类饼图 -->
      <el-col :span="12">
        <div class="card">
          <div class="card-header">
            <h3>植被覆盖分类</h3>
          </div>
          <div class="chart-container">
            <canvas ref="pieChartRef"></canvas>
          </div>
        </div>
      </el-col>
      
      <!-- 趋势折线图 -->
      <el-col :span="12">
        <div class="card">
          <div class="card-header">
            <h3>植被覆盖率趋势</h3>
          </div>
          <div class="chart-container">
            <canvas ref="lineChartRef"></canvas>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <!-- 最近分析 -->
      <el-col :span="12">
        <div class="card">
          <div class="card-header">
            <h3>最近分析</h3>
            <el-button type="primary" size="small" @click="$router.push('/ndvi')">查看更多</el-button>
          </div>
          <el-table :data="recentAnalysis" stripe size="small">
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="vegetation_ratio" label="覆盖率">
              <template #default="{ row }">
                <el-tag :type="getTagType(row.vegetation_ratio)">
                  {{ row.vegetation_ratio }}%
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="时间" width="160" />
          </el-table>
        </div>
      </el-col>
      
      <!-- 快速操作 -->
      <el-col :span="12">
        <div class="card">
          <div class="card-header">
            <h3>快速操作</h3>
          </div>
          <div class="quick-actions">
            <el-button type="success" size="large" @click="$router.push('/data')">
              <el-icon><Upload /></el-icon> 上传数据
            </el-button>
            <el-button type="primary" size="large" @click="$router.push('/ndvi')">
              <el-icon><PictureFilled /></el-icon> NDVI分析
            </el-button>
            <el-button type="warning" size="large" @click="$router.push('/map')">
              <el-icon><MapLocation /></el-icon> 地图探索
            </el-button>
            <el-button type="info" size="large" @click="$router.push('/reports')">
              <el-icon><Document /></el-icon> 生成报告
            </el-button>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Chart, registerables } from 'chart.js'
import api from '@/api'

Chart.register(...registerables)

const pieChartRef = ref()
const lineChartRef = ref()
const stats = ref({})
const recentAnalysis = ref([])

let pieChart = null
let lineChart = null

function getTagType(ratio) {
  if (ratio >= 50) return 'success'
  if (ratio >= 30) return 'warning'
  return 'danger'
}

async function fetchData() {
  try {
    const [statsRes, pieRes, lineRes] = await Promise.all([
      api.visualization.getStats(),
      api.visualization.getChartData('pie'),
      api.visualization.getChartData('line')
    ])
    
    if (statsRes.code === 200) {
      stats.value = statsRes.data
      recentAnalysis.value = statsRes.data.time_series?.slice(0, 5) || []
    }
    
    if (pieRes.code === 200 && pieRes.data.datasets?.[0]?.data?.length) {
      initPieChart(pieRes.data)
    }
    
    if (lineRes.code === 200 && lineRes.data.labels?.length) {
      initLineChart(lineRes.data)
    }
  } catch (error) {
    console.error('Failed to fetch dashboard data:', error)
  }
}

function initPieChart(data) {
  if (pieChart) pieChart.destroy()
  pieChart = new Chart(pieChartRef.value, {
    type: 'doughnut',
    data: data,
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'right' }
      }
    }
  })
}

function initLineChart(data) {
  if (lineChart) lineChart.destroy()
  lineChart = new Chart(lineChartRef.value, {
    type: 'line',
    data: data,
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: { beginAtZero: true, max: 100 }
      }
    }
  })
}

onMounted(fetchData)
</script>

<style scoped lang="scss">
.stat-row {
  margin-bottom: 20px;
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
  
  .el-button {
    height: 60px;
    font-size: 16px;
  }
}

.chart-container {
  height: 280px;
}
</style>
