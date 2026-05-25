<template>
  <div class="contacts-container">
    <div class="contacts-header">
      <h2>联系人</h2>
    </div>
    
    <div class="contacts-tabs">
      <el-button 
        :class="{ active: activeTab === 'de' }" 
        @click="activeTab = 'de'"
      >
        数字员工
      </el-button>
      <el-button 
        :class="{ active: activeTab === 'users' }" 
        @click="activeTab = 'users'"
      >
        用户
      </el-button>
    </div>

    <div class="contacts-list" v-if="activeTab === 'de'">
      <div
        v-for="de in digitalEmployees"
        :key="de.id"
        class="contact-item"
        @click="startChat(de)"
      >
        <div class="avatar">
          <span>{{ de.name.charAt(0) }}</span>
        </div>
        <div class="contact-info">
          <div class="contact-name">{{ de.name }}</div>
          <div class="contact-desc">{{ de.description }}</div>
        </div>
        <el-button type="primary" size="small">发起对话</el-button>
      </div>
    </div>

    <div class="contacts-list" v-else>
      <div
        v-for="user in users"
        :key="user.uid"
        class="contact-item"
      >
        <div class="avatar">
          <span>{{ user.nickname?.charAt(0) || '?' }}</span>
        </div>
        <div class="contact-info">
          <div class="contact-name">{{ user.nickname }}</div>
          <div class="contact-phone">{{ user.phone }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { deApi, chatApi } from '../api'

const router = useRouter()
const activeTab = ref('de')
const digitalEmployees = ref([])
const users = ref([])

const loadDigitalEmployees = async () => {
  try {
    const response = await deApi.list({ page: 1, page_size: 20 })
    if (response.code === 0) {
      digitalEmployees.value = response.data.list
    }
  } catch (error) {
    console.error('加载数字员工失败:', error)
  }
}

const loadUsers = async () => {
  try {
    const response = await deApi.list({ page: 1, page_size: 20 })
    if (response.code === 0) {
      users.value = response.data.list
    }
  } catch (error) {
    console.error('加载用户失败:', error)
  }
}

const startChat = async (de) => {
  try {
    const response = await chatApi.createSession({
      type: 'single_de',
      de_id: de.id
    })
    if (response.code === 0) {
      router.push('/chat')
    }
  } catch (error) {
    console.error('创建会话失败:', error)
  }
}

onMounted(() => {
  loadDigitalEmployees()
})
</script>

<style scoped>
.contacts-container {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 20px;
}

.contacts-header {
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.contacts-header h2 {
  margin: 0;
  font-size: 24px;
}

.contacts-tabs {
  margin: 20px 0;
  display: flex;
  gap: 10px;
}

.contacts-tabs button {
  padding: 8px 20px;
  border-radius: 20px;
}

.contacts-tabs button.active {
  background-color: #667eea;
  color: white;
}

.contacts-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.contact-item {
  display: flex;
  align-items: center;
  background: white;
  padding: 15px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 18px;
  margin-right: 15px;
}

.contact-info {
  flex: 1;
}

.contact-name {
  font-size: 16px;
  font-weight: 500;
  margin-bottom: 4px;
}

.contact-desc,
.contact-phone {
  font-size: 14px;
  color: #999;
}
</style>