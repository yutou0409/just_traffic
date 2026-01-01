<template>
  <div class="layout-container">
    <!-- 侧边栏 -->
    <div class="sidebar">
      <div class="logo">
        <span class="logo-icon">🌿</span>
        <span class="logo-text">植被分析系统</span>
      </div>
      
      <el-menu :default-active="route.path" router background-color="#2E7D32" text-color="#fff" 
               active-text-color="#A5D6A7">
        <el-menu-item index="/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>仪表盘</span>
        </el-menu-item>
        
        <el-menu-item index="/data" v-if="canAccess(['admin', 'analyst'])">
          <el-icon><FolderOpened /></el-icon>
          <span>数据管理</span>
        </el-menu-item>
        
        <el-menu-item index="/ndvi">
          <el-icon><PictureFilled /></el-icon>
          <span>NDVI分析</span>
        </el-menu-item>
        
        <el-menu-item index="/mae" v-if="canAccess(['admin', 'analyst'])">
          <el-icon><Cpu /></el-icon>
          <span>MAE模型</span>
        </el-menu-item>
        
        <el-menu-item index="/map">
          <el-icon><MapLocation /></el-icon>
          <span>地图探索</span>
        </el-menu-item>
        
        <el-menu-item index="/reports">
          <el-icon><Document /></el-icon>
          <span>分析报告</span>
        </el-menu-item>
        
        <el-menu-item index="/monitor" v-if="canAccess(['admin', 'operator'])">
          <el-icon><Monitor /></el-icon>
          <span>系统监控</span>
        </el-menu-item>
        
        <el-menu-item index="/users" v-if="canAccess(['admin'])">
          <el-icon><User /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
      </el-menu>
    </div>
    
    <!-- 主内容区 -->
    <div class="main-content">
      <div class="header">
        <div class="header-left">
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item>{{ route.meta.title }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" icon="User" />
              <span class="username">{{ userStore.user?.username || '用户' }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人信息</el-dropdown-item>
                <el-dropdown-item command="password">修改密码</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
      
      <div class="content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

function canAccess(roles) {
  return roles.includes(userStore.user?.role)
}

function handleCommand(command) {
  if (command === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  } else if (command === 'profile') {
    // 显示个人信息对话框
  } else if (command === 'password') {
    // 显示修改密码对话框
  }
}
</script>

<style scoped lang="scss">
.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  
  .logo-icon {
    font-size: 28px;
    margin-right: 10px;
  }
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  
  .username {
    margin: 0 8px;
    color: #303133;
  }
}

:deep(.el-menu) {
  border-right: none;
  
  .el-menu-item {
    &:hover {
      background-color: rgba(255, 255, 255, 0.1) !important;
    }
    
    &.is-active {
      background-color: rgba(255, 255, 255, 0.2) !important;
    }
  }
}
</style>
