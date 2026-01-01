<template>
  <div class="map-explorer">
    <el-row :gutter="20">
      <!-- 左侧：控制面板 -->
      <el-col :span="6">
        <div class="card">
          <div class="card-header">
            <h3>图层控制</h3>
          </div>
          
          <div class="layer-list">
            <div class="layer-item" v-for="layer in layers" :key="layer.id">
              <el-checkbox v-model="layer.visible" @change="toggleLayer(layer)">
                {{ layer.name }}
              </el-checkbox>
              <el-slider v-if="layer.visible" v-model="layer.opacity" :min="0" :max="100" 
                         size="small" @change="updateOpacity(layer)" />
            </div>
          </div>
        </div>
        
        <div class="card" style="margin-top: 20px;">
          <div class="card-header">
            <h3>区域分析</h3>
          </div>
          
          <el-button type="primary" @click="startDrawing" :disabled="drawing" style="width: 100%">
            <el-icon><Edit /></el-icon> 绘制分析区域
          </el-button>
          
          <div v-if="regionStats" class="region-stats">
            <h4>区域统计</h4>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item label="植被覆盖率">
                <el-tag type="success">{{ regionStats.vegetation_ratio }}%</el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="NDVI均值">
                {{ regionStats.mean_ndvi?.toFixed(4) }}
              </el-descriptions-item>
              <el-descriptions-item label="像素数量">
                {{ regionStats.pixel_count }}
              </el-descriptions-item>
            </el-descriptions>
          </div>
        </div>
        
        <div class="card" style="margin-top: 20px;">
          <div class="card-header">
            <h3>书签</h3>
            <el-button type="primary" size="small" @click="saveBookmark">保存</el-button>
          </div>
          
          <div class="bookmark-list">
            <div v-for="bm in bookmarks" :key="bm.id" class="bookmark-item" @click="goToBookmark(bm)">
              <el-icon><MapLocation /></el-icon>
              <span>{{ bm.name }}</span>
            </div>
            <el-empty v-if="!bookmarks.length" description="暂无书签" :image-size="60" />
          </div>
        </div>
      </el-col>
      
      <!-- 右侧：地图 -->
      <el-col :span="18">
        <div class="card" style="height: calc(100vh - 140px);">
          <div ref="mapContainer" class="map-container" style="height: 100%;"></div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import L from 'leaflet'
import api from '@/api'

const mapContainer = ref()
let map = null
let drawnLayer = null

const layers = ref([
  { id: 'osm', name: 'OpenStreetMap', visible: true, opacity: 100, layer: null },
  { id: 'satellite', name: '卫星影像', visible: false, opacity: 100, layer: null },
  { id: 'ndvi', name: 'NDVI图层', visible: false, opacity: 70, layer: null }
])

const drawing = ref(false)
const regionStats = ref(null)
const bookmarks = ref([])
const latestNdviId = ref(null)

function initMap() {
  map = L.map(mapContainer.value).setView([39.9, 116.4], 10)
  
  // 添加底图
  layers.value[0].layer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap'
  }).addTo(map)
  
  layers.value[1].layer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
    attribution: '© Esri'
  })
  
  // 添加绘制控件
  drawnLayer = L.featureGroup().addTo(map)
  
  map.on('click', handleMapClick)
}

function toggleLayer(layer) {
  if (layer.visible) {
    layer.layer?.addTo(map)
  } else {
    layer.layer?.remove()
  }
}

function updateOpacity(layer) {
  layer.layer?.setOpacity(layer.opacity / 100)
}

function startDrawing() {
  drawing.value = true
  ElMessage.info('请在地图上点击绘制分析区域（点击4个点形成矩形）')
  
  let points = []
  let tempMarkers = []
  
  const clickHandler = (e) => {
    points.push(e.latlng)
    const marker = L.circleMarker(e.latlng, { radius: 5, color: 'red' }).addTo(map)
    tempMarkers.push(marker)
    
    if (points.length >= 4) {
      map.off('click', clickHandler)
      drawing.value = false
      
      // 创建矩形
      const bounds = L.latLngBounds(points)
      const rect = L.rectangle(bounds, { color: '#ff7800', weight: 2 }).addTo(drawnLayer)
      
      // 清除临时标记
      tempMarkers.forEach(m => m.remove())
      
      // 分析区域
      analyzeRegion(bounds)
    }
  }
  
  map.on('click', clickHandler)
}

async function analyzeRegion(bounds) {
  if (!latestNdviId.value) {
    ElMessage.warning('请先在NDVI分析页面计算NDVI结果')
    return
  }
  
  try {
    const res = await api.vegetation.analyzeRegion({
      ndvi_result_id: latestNdviId.value,
      bounds: {
        minLat: bounds.getSouth(),
        maxLat: bounds.getNorth(),
        minLng: bounds.getWest(),
        maxLng: bounds.getEast()
      }
    })
    
    if (res.code === 200) {
      regionStats.value = res.data.statistics
      ElMessage.success(`区域植被覆盖率: ${res.data.statistics.vegetation_ratio}%`)
    }
  } catch (error) {
    ElMessage.error('区域分析失败，请确保已计算NDVI')
  }
}

async function fetchLatestNdvi() {
  try {
    const res = await api.vegetation.getNDVIList({ page_size: 1 })
    if (res.code === 200) {
      const results = res.data.results || res.data
      if (results.length > 0) {
        latestNdviId.value = results[0].id
      }
    }
  } catch (error) {
    console.log('No NDVI results yet')
  }
}

function handleMapClick(e) {
  // 普通点击处理
}

async function saveBookmark() {
  const name = await ElMessageBox.prompt('请输入书签名称', '保存书签', {
    confirmButtonText: '保存',
    cancelButtonText: '取消'
  })
  
  if (name.value) {
    const center = map.getCenter()
    try {
      await api.visualization.saveBookmark({
        name: name.value,
        center_lat: center.lat,
        center_lng: center.lng,
        zoom: map.getZoom()
      })
      ElMessage.success('书签保存成功')
      fetchBookmarks()
    } catch (error) {
      ElMessage.error('保存失败')
    }
  }
}

function goToBookmark(bm) {
  map.setView([bm.center_lat, bm.center_lng], bm.zoom)
}

async function fetchBookmarks() {
  try {
    const res = await api.visualization.getBookmarks()
    if (res.code === 200) {
      bookmarks.value = res.data.results || res.data
    }
  } catch (error) {
    console.error('Failed to fetch bookmarks:', error)
  }
}

onMounted(() => {
  initMap()
  fetchBookmarks()
  fetchLatestNdvi()
})

onUnmounted(() => {
  map?.remove()
})
</script>

<style scoped lang="scss">
.layer-list {
  .layer-item {
    padding: 10px 0;
    border-bottom: 1px solid #ebeef5;
    
    &:last-child {
      border-bottom: none;
    }
    
    .el-slider {
      margin-top: 10px;
      padding: 0 10px;
    }
  }
}

.region-stats {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
  
  h4 {
    margin-bottom: 10px;
    font-size: 14px;
    color: #303133;
  }
}

.bookmark-list {
  .bookmark-item {
    display: flex;
    align-items: center;
    padding: 8px 10px;
    cursor: pointer;
    border-radius: 4px;
    
    &:hover {
      background: #f5f7fa;
    }
    
    .el-icon {
      margin-right: 8px;
      color: #409EFF;
    }
  }
}

.map-container {
  border-radius: 8px;
  overflow: hidden;
}
</style>
