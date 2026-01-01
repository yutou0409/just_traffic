import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  baseURL: '/api',
  timeout: 60000
})

request.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => Promise.reject(error)
)

request.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    ElMessage.error(error.response?.data?.message || '请求失败')
    return Promise.reject(error)
  }
)

export default {
  auth: {
    login: data => request.post('/users/login/', data),
    register: data => request.post('/users/register/', data),
    logout: () => request.post('/users/logout/'),
    getProfile: () => request.get('/users/profile/'),
    updateProfile: data => request.put('/users/profile/', data),
    changePassword: data => request.post('/users/change-password/', data)
  },

  users: {
    list: params => request.get('/users/admin/users/', { params }),
    get: id => request.get(`/users/admin/users/${id}/`),
    update: (id, data) => request.put(`/users/admin/users/${id}/`, data),
    delete: id => request.delete(`/users/admin/users/${id}/`)
  },

  data: {
    list: params => request.get('/data/files/', { params }),
    upload: (file, onProgress) => {
      const formData = new FormData()
      formData.append('file', file)
      return request.post('/data/files/upload/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: e => onProgress?.(Math.round(e.loaded / e.total * 100))
      })
    },
    get: id => request.get(`/data/files/${id}/`),
    delete: id => request.delete(`/data/files/${id}/`),
    export: fileIds => request.post('/data/exports/create/', { file_ids: fileIds }),
    getExports: () => request.get('/data/exports/')
  },

  vegetation: {
    calculateNDVI: data => request.post('/vegetation/ndvi/calculate/', data),
    getNDVIList: params => request.get('/vegetation/ndvi/', { params }),
    getNDVIDetail: id => request.get(`/vegetation/ndvi/${id}/`),
    analyzeRegion: data => request.post('/vegetation/analysis/region/', data),
    getAnalysisList: () => request.get('/vegetation/analysis/'),
    generateReport: data => request.post('/vegetation/reports/generate/', data),
    getReports: () => request.get('/vegetation/reports/')
  },

  model: {
    getModels: () => request.get('/model/mae/'),
    runInference: data => request.post('/model/mae/inference/', data),
    getResults: params => request.get('/model/mae/results/', { params }),
    getResult: id => request.get(`/model/mae/results/${id}/`)
  },

  visualization: {
    getLayers: () => request.get('/visualization/layers/'),
    getStats: () => request.get('/visualization/stats/'),
    getChartData: type => request.get('/visualization/chart-data/', { params: { type } }),
    getTileLayers: () => request.get('/visualization/tile-layers/'),
    saveBookmark: data => request.post('/visualization/bookmarks/', data),
    getBookmarks: () => request.get('/visualization/bookmarks/')
  },

  monitor: {
    getDashboard: () => request.get('/monitor/dashboard/'),
    getVisitTrend: days => request.get('/monitor/visit-trend/', { params: { days } }),
    getHourlyTrend: () => request.get('/monitor/hourly-trend/'),
    getRegionStats: () => request.get('/monitor/region-stats/'),
    getRoleStats: () => request.get('/monitor/role-stats/'),
    getAccessLogs: params => request.get('/monitor/access-logs/', { params }),
    getErrorLogs: params => request.get('/monitor/error-logs/', { params }),
    resolveError: id => request.post(`/monitor/error-logs/${id}/resolve/`)
  }
}
