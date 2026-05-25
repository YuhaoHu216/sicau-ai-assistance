<template>
  <div class="settings-container">
    <div class="header">
      <h2>个人设置</h2>
    </div>

    <el-form :model="userForm" label-width="120px" class="settings-form">
      <el-form-item label="用户名">
        <el-input v-model="userForm.username" disabled />
      </el-form-item>
      <el-form-item label="手机号">
        <el-input v-model="userForm.phone" disabled />
      </el-form-item>
      <el-form-item label="邮箱">
        <el-input v-model="userForm.email" />
      </el-form-item>
      <el-form-item label="角色">
        <el-tag :type="userForm.role === 'admin' ? 'danger' : 'success'">
          {{ userForm.role === 'admin' ? '管理员' : '普通用户' }}
        </el-tag>
      </el-form-item>
      <el-form-item label="注册时间">
        <span>{{ formatDate(userForm.created_at) }}</span>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="saveSettings">保存修改</el-button>
      </el-form-item>
    </el-form>

    <div class="password-section">
      <h3>修改密码</h3>
      <el-form :model="passwordForm" label-width="120px" class="password-form">
        <el-form-item label="原密码">
          <el-input type="password" v-model="passwordForm.old_password" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input type="password" v-model="passwordForm.new_password" />
        </el-form-item>
        <el-form-item label="确认新密码">
          <el-input type="password" v-model="passwordForm.confirm_password" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="changePassword">修改密码</el-button>
        </el-form-item>
      </el-form>
    </div>

    <div class="logout-section">
      <el-button type="danger" @click="logout">退出登录</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { userApi } from '../api'

const userForm = reactive({
  username: '',
  phone: '',
  email: '',
  role: '',
  created_at: ''
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: ''
})

const loadUserInfo = async () => {
  try {
    const response = await userApi.profile()
    if (response.code === 0) {
      const user = response.data
      userForm.username = user.username
      userForm.phone = user.phone
      userForm.email = user.email || ''
      userForm.role = user.role
      userForm.created_at = user.created_at
    }
  } catch (error) {
    console.error('加载用户信息失败:', error)
  }
}

const saveSettings = async () => {
  try {
    await userApi.update({ email: userForm.email })
    alert('修改成功')
  } catch (error) {
    console.error('保存失败:', error)
    alert('保存失败')
  }
}

const changePassword = async () => {
  if (passwordForm.new_password !== passwordForm.confirm_password) {
    alert('两次输入的密码不一致')
    return
  }
  
  try {
    await userApi.changePassword(passwordForm)
    alert('密码修改成功')
    passwordForm.old_password = ''
    passwordForm.new_password = ''
    passwordForm.confirm_password = ''
  } catch (error) {
    console.error('修改密码失败:', error)
    alert('修改密码失败')
  }
}

const logout = () => {
  if (confirm('确定要退出登录吗？')) {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    window.location.href = '/login'
  }
}

const formatDate = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  return `${date.getFullYear()}-${(date.getMonth() + 1).toString().padStart(2, '0')}-${date.getDate().toString().padStart(2, '0')} ${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`
}

onMounted(() => {
  loadUserInfo()
})
</script>

<style scoped>
.settings-container {
  padding: 20px;
  max-width: 600px;
}

.header {
  margin-bottom: 30px;
}

.header h2 {
  margin: 0;
}

.settings-form {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;
}

.password-section {
  background: #fff;
  border-radius: 8px;
  padding: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;
}

.password-section h3 {
  margin: 0 0 20px;
}

.logout-section {
  text-align: right;
}
</style>