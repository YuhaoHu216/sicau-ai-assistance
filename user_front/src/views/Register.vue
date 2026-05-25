<template>
  <div class="register-container">
    <div class="register-box">
      <h2>用户注册</h2>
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
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input 
            type="password" 
            v-model="form.confirmPassword" 
            placeholder="请确认密码"
            @input="handleInput('confirmPassword', $event)"
          />
        </el-form-item>
        <el-form-item label="昵称" prop="nickname">
          <el-input 
            v-model="form.nickname" 
            placeholder="请输入昵称"
            @input="handleInput('nickname', $event)"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleRegister" class="register-btn">注册</el-button>
          <el-button @click="goLogin" class="login-btn">返回登录</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import { useRouter } from 'vue-router'
import { userApi } from '../api'

const router = useRouter()

const form = reactive({
  phone: '',
  password: '',
  confirmPassword: '',
  nickname: ''
})

const handleInput = (field, event) => {
  // 移除所有空格
  form[field] = event.replace(/\s+/g, '')
}

const handleRegister = async () => {
  if (form.password !== form.confirmPassword) {
    alert('两次输入的密码不一致')
    return
  }

  try {
    const response = await userApi.register({
      phone: form.phone,
      password: form.password,
      nickname: form.nickname
    })
    if (response.code === 0) {
      alert('注册成功')
      router.push('/')
    } else {
      alert(response.msg)
    }
  } catch (error) {
    console.error('注册失败:', error)
    alert('注册失败')
  }
}

const goLogin = () => {
  router.push('/')
}
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.register-box {
  background: white;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  width: 400px;
}

.register-box h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
}

.register-btn {
  width: 45%;
  margin-right: 10%;
}

.login-btn {
  width: 45%;
}
</style>