<template>
  <div class="system-monitor">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :span="4">
        <div class="stat-card">
          <div class="stat-icon blue"><el-icon><View /></el-icon></div>
          <div class="stat-info">
            <h4>{{ dashboard.total_visits || 0 }}</h4>
            <p>总访问量</p>
          </div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-card">
          <div class="stat-icon green"><el-icon><Sunny /></el-icon></div>
          <div class="stat-info">
            <h4>{{ dashboard.today_visits || 0 }}</h4>
            <p>今日访问</p>
          </div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-card">
          <div class="stat-icon orange"><el-icon><User /></el-icon></div>
          <div class="stat-info">
            <h4>{{ dashboard.active_users || 0 }}</h4>
            <p>活跃用户</p>
          </div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-card">
          <div class="stat-icon blue"><el-icon><UserFilled /></el-icon></div>
          <div class="stat-info">
            <h4>{{ dashboard.total_users || 0 }}</h4>
            <p>总用户数</p>
          </div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-card">
          <div class="stat-icon red"><el-icon><Warning /></el-icon></div>
          <div class="stat-info">
            <h4>{{ dashboard.error_count || 0 }}</h4>
            <p>未处理错误</p>
          </div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="stat-card">
          <div class="stat-icon green"><el-icon><Timer /></el-icon></div>
          <div class="stat-info">
            <h4>{{ dashboard.avg_response_time || 0 }}ms</h4>
            <p>平均响应</p>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <!-- 访问趋势 -->
      <el-col :span="16">
        <div class="card">
          <div class="card-header">
            <h3>访问趋势</h3>
            <el-radio-group v-model="trendDays" size="small" @change="fetchVisitTrend">
              <el-radio-button :label="7">7天</el-radio-button>
              <el-radio-button :label="14">14天</el-radio-button>
              <el-radio-button :label="30">30天</el-radio-button>
            </el-radio-group>
          </div>
          <div class="chart-container">
            <canvas ref="trendChartRef"></canvas>
          </div>
        </div>
      </el-col>
      
      <!-- 用户角色分布 -->
      <el-col :span="8">
        <div class="card">
          <div class="card-header">
            <h3>用户角色分布</h3>
          </div>
          <div class="chart-container">
            <canvas ref="roleChartRef"></canvas>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <!-- 小时访问热力 -->
      <el-col :span="12">
        <div class="card">
          <div class="card-header">
            <h3>今日访问热力</h3>
          </div>
          <div class="chart-container">
            <canvas ref="hourlyChartRef"></canvas>
          </div>
        </div>
      </el-col>
      
      <!-- 地区分布 -->
      <el-col :span="12">
        <div class="card">
          <div class="card-header">
            <h3>访问地区分布</h3>
          </div>
          <el-table :data="regionStats" stripe size="small" max-height="280">
            <el-table-column prop="region" label="地区" />
            <el-table-column prop="count" label="访问量" width="100" />
            <el-table-column prop="percentage" label="占比" width="120">
              <template #default="{ row }">
                <el-progress :percentage="row.percentage" :stroke-width="10" />
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>

    <!-- 访问日志 -->
    <div class="card" style="margin-top: 20px;">
      <div class="card-header">
        <h3>访问日志</h3>
        <el-button type="primary" size="small" @click="fetchAccessLogs">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
      
      <el-table :data="accessLogs" v-loading="logsLoading" stripe size="small">
        <el-table-column prop="username" label="用户" width="100">
          <template #default="{ row }">{{ row.username || '匿名' }}</template>
        </el-table-column>
        <el-table-column prop="path" label="路径" min-width="200" />
        <el-table-column prop="method" label="方法" width="80">
          <template #default="{ row }">
            <el-tag :type="row.method === 'GET' ? 'success' : 'warning'" size="small">
              {{ row.method }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status_code" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status_code < 400 ? 'success' : 'danger'" size="small">
              {{ row.status_code }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="ip_address" label="IP" width="130" />
        <el-table-column prop="response_time" label="响应(ms)" width="100">
          <template #default="{ row }">{{ row.response_time?.toFixed(1) }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="180" />
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Chart, registerables } from 'chart.js'
import api from '@/api'

Chart.register(...registerables)

const trendChartRef = ref()
const roleChartRef = ref()
const hourlyChartRef = ref()

let trendChart = null
let roleChart = null
let hourlyChart = null

const dashboard = ref({})
const trendDays = ref(7)
const regionStats = ref([])
const accessLogs = ref([])
const logsLoading = ref(false)

async function fetchDashboard() {
  try {
    const res = await api.monitor.getDashboard()
    if (res.code === 200) {
      dashboard.value = res.data
    }
  } catch (error) {
    console.error('Failed to fetch dashboard:', error)
  }
}

async function fetchVisitTrend() {
  try {
    const res = await api.monitor.getVisitTrend(trendDays.value)
    if (res.code === 200) {
      initTrendChart(res.data)
    }
  } catch (error) {
    console.error('Failed to fetch trend:', error)
  }
}

async function fetchRoleStats() {
  try {
    const res = await api.monitor.getRoleStats()
    if (res.code === 200) {
      initRoleChart(res.data)
    }
  } catch (error) {
    console.error('Failed to fetch role stats:', error)
  }
}

async function fetchHourlyTrend() {
  try {
    const res = await api.monitor.getHourlyTrend()
    if (res.code === 200) {
      initHourlyChart(res.data)
    }
  } catch (error) {
    console.error('Failed to fetch hourly trend:', error)
  }
}

async function fetchRegionStats() {
  try {
    const res = await api.monitor.getRegionStats()
    if (res.code === 200) {
      regionStats.value = res.data
    }
  } catch (error) {
    console.error('Failed to fetch region stats:', error)
  }
}

async function fetchAccessLogs() {
  logsLoading.value = true
  try {
    const res = await api.monitor.getAccessLogs({ page_size: 20 })
    if (res.code === 200) {
      accessLogs.value = res.data.results || res.data
    }
  } finally {
    logsLoading.value = false
  }
}

function initTrendChart(data) {
  if (trendChart) trendChart.destroy()
  trendChart = new Chart(trendChartRef.value, {
    type: 'line',
    data: {
      labels: data.map(d => d.date),
      datasets: [{
        label: '访问量',
        data: data.map(d => d.count),
        borderColor: '#409EFF',
        backgroundColor: 'rgba(64, 158, 255, 0.1)',
        fill: true,
        tension: 0.4
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } }
    }
  })
}

function initRoleChart(data) {
  if (roleChart) roleChart.destroy()
  roleChart = new Chart(roleChartRef.value, {
    type: 'doughnut',
    data: {
      labels: data.map(d => d.role_display),
      datasets: [{
        data: data.map(d => d.count),
        backgroundColor: ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C']
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false
    }
  })
}

function initHourlyChart(data) {
  if (hourlyChart) hourlyChart.destroy()
  hourlyChart = new Chart(hourlyChartRef.value, {
    type: 'bar',
    data: {
      labels: data.map(d => new Date(d.hour).getHours() + ':00'),
      datasets: [{
        label: '访问量',
        data: data.map(d => d.count),
        backgroundColor: '#67C23A'
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } }
    }
  })
}

onMounted(() => {
  fetchDashboard()
  fetchVisitTrend()
  fetchRoleStats()
  fetchHourlyTrend()
  fetchRegionStats()
  fetchAccessLogs()
})
</script>

<style scoped lang="scss">
.stat-row {
  margin-bottom: 20px;
}

.chart-container {
  height: 280px;
}
</style>
