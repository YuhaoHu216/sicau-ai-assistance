<template>
  <div class="users-container">
    <div class="header">
      <h2>用户管理</h2>
      <el-button type="primary" @click="showAddModal = true">
        <el-icon><Plus /></el-icon>
        添加用户
      </el-button>
    </div>

    <el-table :data="users" border>
      <el-table-column prop="uid" label="ID" width="80" />
      <el-table-column prop="phone" label="手机号" />
      <el-table-column prop="nickname" label="昵称" />
      <el-table-column prop="role" label="角色">
        <template #default="scope">
          <el-tag :type="scope.row.role === 'admin' ? 'danger' : 'success'">
            {{ scope.row.role === 'admin' ? '管理员' : '普通用户' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="注册时间" />
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <div class="actions">
            <el-button size="small" @click="editUser(scope.row)">编辑</el-button>
            <el-button 
              size="small" 
              type="danger" 
              @click="deleteUser(scope.row.uid)"
              :disabled="scope.row.role === 'admin'"
            >
              删除
            </el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <!-- 编辑用户弹窗 -->
    <el-dialog title="编辑用户" v-model="showEditModal">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="昵称">
          <el-input v-model="editForm.nickname" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="editForm.role">
            <el-option label="普通用户" value="user" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditModal = false">取消</el-button>
        <el-button type="primary" @click="saveEdit">保存</el-button>
      </template>
    </el-dialog>

    <!-- 添加用户弹窗 -->
    <el-dialog title="添加用户" v-model="showAddModal">
      <el-form :model="addForm" label-width="100px">
        <el-form-item label="昵称">
          <el-input v-model="addForm.nickname" placeholder="请输入昵称" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="addForm.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="addForm.password" type="password" placeholder="请输入密码" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="addForm.role">
            <el-option label="普通用户" value="user" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddModal = false">取消</el-button>
        <el-button type="primary" @click="saveAdd">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { userApi } from '../api'

const users = ref([])
const showEditModal = ref(false)
const showAddModal = ref(false)

const editForm = reactive({
  uid: null,
  nickname: '',
  role: 'user'
})

const addForm = reactive({
  nickname: '',
  phone: '',
  password: '',
  role: 'user'
})

const loadUsers = async () => {
  try {
    const response = await userApi.list({ page: 1, page_size: 100 })
    if (response.code === 0) {
      users.value = response.data.list
    }
  } catch (error) {
    console.error('加载用户失败:', error)
  }
}

const editUser = (user) => {
  editForm.uid = user.uid
  editForm.nickname = user.nickname
  editForm.role = user.role
  showEditModal.value = true
}

const saveEdit = async () => {
  try {
    await userApi.update(editForm)
    showEditModal.value = false
    loadUsers()
    alert('修改成功')
  } catch (error) {
    console.error('修改失败:', error)
    alert('修改失败')
  }
}

const deleteUser = async (uid) => {
  if (confirm('确定删除该用户吗？')) {
    try {
      await userApi.delete({ uid })
      loadUsers()
      alert('删除成功')
    } catch (error) {
      console.error('删除失败:', error)
      alert('删除失败')
    }
  }
}

const saveAdd = async () => {
  if (!addForm.nickname || !addForm.phone || !addForm.password) {
    alert('请填写完整信息')
    return
  }
  
  try {
    await userApi.create(addForm)
    showAddModal.value = false
    loadUsers()
    // 重置表单
    addForm.nickname = ''
    addForm.phone = ''
    addForm.password = ''
    addForm.role = 'user'
    alert('添加成功')
  } catch (error) {
    console.error('添加失败:', error)
    alert('添加失败')
  }
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.users-container {
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h2 {
  margin: 0;
}

.actions {
  display: flex;
  gap: 8px;
  flex-wrap: nowrap;
}
</style>