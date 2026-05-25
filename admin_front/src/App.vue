<template>
  <div class="app-container">
    <router-view v-if="!isLoggedIn || $route.path === '/'" />
    <template v-else>
      <div class="admin-layout">
        <aside class="sidebar">
          <div class="logo">
            <h2>智能对话系统</h2>
          </div>
          <nav class="menu">
            <el-menu :default-active="activeMenu" mode="vertical" background-color="#2c3e50" text-color="#fff" active-text-color="#409eff">
              <el-menu-item index="users" @click="navigate('users')">
                <i class="el-icon-user"></i>
                <span>用户管理</span>
              </el-menu-item>
              <el-menu-item index="chat" @click="navigate('chat')">
                <i class="el-icon-chat-dot-round"></i>
                <span>聊天数据管理</span>
              </el-menu-item>
              <el-menu-item index="llm" @click="navigate('llm')">
                <i class="el-icon-s-tools"></i>
                <span>模型管理</span>
              </el-menu-item>
              <el-menu-item index="function" @click="navigate('function')">
                <i class="el-icon-setting"></i>
                <span>工具管理</span>
              </el-menu-item>
              <el-menu-item index="de" @click="navigate('de')">
                <i class="el-icon-headset"></i>
                <span>数字员工管理</span>
              </el-menu-item>
              <el-menu-item index="data-screen" @click="navigate('data-screen')">
                <i class="el-icon-data-board"></i>
                <span>数据可视化大屏</span>
              </el-menu-item>
              <el-menu-item index="spider" @click="navigate('spider')">
                <i class="el-icon-crawler"></i>
                <span>爬虫源管理</span>
              </el-menu-item>
              <el-menu-item index="news" @click="navigate('news')">
                <i class="el-icon-document"></i>
                <span>新闻信息管理</span>
              </el-menu-item>
              <el-menu-item index="analysis" @click="navigate('analysis')">
                <i class="el-icon-data-analysis"></i>
                <span>智能问数</span>
              </el-menu-item>
            </el-menu>
          </nav>
          <div class="logout">
            <el-button @click="logout">退出登录</el-button>
          </div>
        </aside>
        <main class="main-content" :class="{ 'fullscreen': isDataScreen }">
          <router-view />
        </main>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { userApi } from './api'

const router = useRouter()
const route = useRoute()

const isLoggedIn = ref(false)

const isDataScreen = computed(() => route.path === '/data-screen')

const activeMenu = computed(() => {
  const path = route.path.replace('/', '')
  return path || 'dashboard'
})

const navigate = (path) => {
  router.push(`/${path}`)
}

const logout = async () => {
  try {
    await userApi.logout()
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    isLoggedIn.value = false
    router.push('/')
  } catch (error) {
    console.error('退出失败:', error)
  }
}

const checkLoginStatus = () => {
  const token = localStorage.getItem('token')
  isLoggedIn.value = !!token
}

onMounted(() => {
  checkLoginStatus()
})

router.afterEach(() => {
  checkLoginStatus()
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: #f5f7fa;
}

.app-container {
  min-height: 100vh;
}

.admin-layout {
  display: flex;
  height: 100vh;
}

.sidebar {
  width: 200px;
  background: linear-gradient(180deg, #2c3e50 0%, #1a252f 100%);
  display: flex;
  flex-direction: column;
  color: white;
  flex-shrink: 0;
}

.logo {
  padding: 20px;
  text-align: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo h2 {
  margin: 0;
  font-size: 16px;
}

.menu {
  flex: 1;
  padding-top: 20px;
}

.logout {
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.logout button {
  width: 100%;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  border: none;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.main-content.fullscreen {
  padding: 0;
}
</style>