<template>
  <div class="de-container">
    <div class="header">
      <h2>数字员工</h2>
    </div>

    <div class="de-grid">
      <div 
        v-for="employee in employees" 
        :key="employee.id" 
        class="de-card"
        @click="startChat(employee)"
      >
        <div class="de-icon">
          <el-icon name="user" />
        </div>
        <h3>{{ employee.name }}</h3>
        <p>{{ employee.description }}</p>
        <el-button size="small" type="primary">开始对话</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { deApi, chatApi } from '../api'

const employees = ref([])

const loadEmployees = async () => {
  try {
    const response = await deApi.list({ page: 1, page_size: 100 })
    if (response.code === 0) {
      employees.value = response.data.list
    }
  } catch (error) {
    console.error('加载数字员工失败:', error)
  }
}

const startChat = async (employee) => {
  try {
    const response = await chatApi.createSession({
      name: `${employee.name}对话`,
      digital_employee_id: employee.id
    })
    if (response.code === 0) {
      window.location.href = '/chat'
    }
  } catch (error) {
    console.error('创建会话失败:', error)
  }
}

onMounted(() => {
  loadEmployees()
})
</script>

<style scoped>
.de-container {
  padding: 20px;
}

.header {
  margin-bottom: 20px;
}

.header h2 {
  margin: 0;
}

.de-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
}

.de-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.de-card:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
  transform: translateY(-2px);
}

.de-icon {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  color: #fff;
  font-size: 28px;
}

.de-card h3 {
  margin: 0 0 8px;
  font-size: 18px;
}

.de-card p {
  margin: 0 0 16px;
  color: #999;
  font-size: 14px;
}
</style>