<template>
  <div class="user-management">
    <div class="card">
      <div class="card-header">
        <h3>用户管理</h3>
        <div>
          <el-input v-model="searchQuery" placeholder="搜索用户" style="width: 200px; margin-right: 10px;" 
                    prefix-icon="Search" @keyup.enter="fetchUsers" />
          <el-select v-model="roleFilter" placeholder="角色筛选" style="width: 120px; margin-right: 10px;" 
                     clearable @change="fetchUsers">
            <el-option label="管理员" value="admin" />
            <el-option label="分析员" value="analyst" />
            <el-option label="普通用户" value="user" />
            <el-option label="运维人员" value="operator" />
          </el-select>
          <el-button type="primary" @click="fetchUsers">
            <el-icon><Search /></el-icon> 搜索
          </el-button>
        </div>
      </div>

      <el-table :data="users" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="email" label="邮箱" min-width="180" />
        <el-table-column prop="phone" label="电话" width="130" />
        <el-table-column prop="role_display" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="getRoleType(row.role)">{{ row.role_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="is_active" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'">
              {{ row.is_active ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="login_count" label="登录次数" width="100" />
        <el-table-column prop="last_login" label="最后登录" width="180" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="editUser(row)">编辑</el-button>
            <el-button v-if="row.is_active" type="warning" size="small" @click="toggleStatus(row)">禁用</el-button>
            <el-button v-else type="success" size="small" @click="toggleStatus(row)">启用</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination v-model:current-page="page" :page-size="20" :total="total" 
                     layout="total, prev, pager, next" @current-change="fetchUsers" />
    </div>

    <!-- 编辑对话框 -->
    <el-dialog v-model="showEditDialog" title="编辑用户" width="500px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="editForm.email" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="editForm.phone" />
        </el-form-item>
        <el-form-item label="部门">
          <el-input v-model="editForm.department" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="editForm.role" style="width: 100%">
            <el-option label="系统管理员" value="admin" />
            <el-option label="数据分析员" value="analyst" />
            <el-option label="普通用户" value="user" />
            <el-option label="运维人员" value="operator" />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="saveUser" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/api'

const users = ref([])
const loading = ref(false)
const page = ref(1)
const total = ref(0)
const searchQuery = ref('')
const roleFilter = ref('')

const showEditDialog = ref(false)
const saving = ref(false)
const editForm = reactive({
  id: null,
  username: '',
  email: '',
  phone: '',
  department: '',
  role: ''
})

function getRoleType(role) {
  const types = { admin: 'danger', analyst: 'warning', user: '', operator: 'info' }
  return types[role] || ''
}

async function fetchUsers() {
  loading.value = true
  try {
    const res = await api.users.list({
      page: page.value,
      search: searchQuery.value,
      role: roleFilter.value
    })
    if (res.code === 200) {
      users.value = res.data.results || res.data
      total.value = res.data.count || users.value.length
    }
  } finally {
    loading.value = false
  }
}

function editUser(user) {
  Object.assign(editForm, {
    id: user.id,
    username: user.username,
    email: user.email,
    phone: user.phone,
    department: user.department,
    role: user.role
  })
  showEditDialog.value = true
}

async function saveUser() {
  saving.value = true
  try {
    const res = await api.users.update(editForm.id, {
      email: editForm.email,
      phone: editForm.phone,
      department: editForm.department,
      role: editForm.role
    })
    if (res.code === 200) {
      ElMessage.success('保存成功')
      showEditDialog.value = false
      fetchUsers()
    }
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

async function toggleStatus(user) {
  const action = user.is_active ? '禁用' : '启用'
  await ElMessageBox.confirm(`确定要${action}用户 ${user.username} 吗？`, '提示', { type: 'warning' })
  
  try {
    if (user.is_active) {
      await api.users.delete(user.id)
    } else {
      await api.users.update(user.id, { is_active: true })
    }
    ElMessage.success(`${action}成功`)
    fetchUsers()
  } catch (error) {
    ElMessage.error(`${action}失败`)
  }
}

onMounted(fetchUsers)
</script>

<style scoped lang="scss">
.el-pagination {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>
