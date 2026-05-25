<template>
  <div class="login-container">
    <div class="login-box">
      <h2>管理端登录</h2>
      <el-form :model="form" ref="formRef" label-width="80px">
        <el-form-item label="手机号" prop="phone">
          <el-input 
            v-model="form.phone" 
            placeholder="请输入手机号" 
            @input="handleInput('phone', $event)"
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input 
            type="password" 
            v-model="form.password" 
            placeholder="请输入密码"
            @input="handleInput('password', $event)"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleLogin" class="login-btn">登录</el-button>
        </el-form-item>
      </el-form>
      <div class="test-info">
        <p>管理员账号：13800138000 / admin123</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { userApi } from '../api'

const router = useRouter()
const formRef = ref(null)

const form = reactive({
  phone: '',
  password: ''
})

const handleInput = (field, event) => {
  // 移除所有空格
  form[field] = event.replace(/\s+/g, '')
}

const handleLogin = async () => {
  try {
    const response = await userApi.login(form)
    if (response.code === 0) {
      localStorage.setItem('token', response.data.token)
      localStorage.setItem('user', JSON.stringify(response.data.user))
      if (response.data.user.role === 'admin') {
        router.push('/dashboard')
      } else {
        alert('非管理员账号禁止登录管理端')
      }
    } else {
      alert(response.msg)
    }
  } catch (error) {
    console.error('登录失败:', error)
    alert('登录失败')
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #1a237e 0%, #4a148c 100%);
}

.login-box {
  background: white;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  width: 400px;
}

.login-box h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
}

.login-btn {
  width: 100%;
}

.test-info {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #eee;
  font-size: 12px;
  color: #999;
  text-align: center;
}

.test-info p {
  margin: 5px 0;
}
</style>