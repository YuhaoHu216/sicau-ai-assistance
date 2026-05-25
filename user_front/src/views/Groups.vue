<template>
  <div class="groups-container">
    <div class="groups-header">
      <h2>群组</h2>
      <el-button type="primary" @click="showCreateModal = true">创建群聊</el-button>
    </div>

    <div class="groups-list">
      <div
        v-for="group in groups"
        :key="group.id"
        class="group-item"
        @click="enterGroupChat(group)"
      >
        <div class="avatar">
          <span>{{ group.name?.charAt(0) || '群' }}</span>
        </div>
        <div class="group-info">
          <div class="group-name">{{ group.name || '未命名群' }}</div>
          <div class="group-meta">{{ group.member_count || 0 }} 名成员</div>
        </div>
        <el-button type="primary" size="small" @click.stop="joinGroup(group)">加入</el-button>
      </div>
    </div>

    <el-dialog title="创建群聊" v-model="showCreateModal" width="700px">
      <el-form :model="groupForm">
        <el-form-item label="群聊名称">
          <el-input v-model="groupForm.name" placeholder="请输入群聊名称" />
        </el-form-item>
        
        <el-form-item label="选择好友">
          <el-select v-model="groupForm.member_ids" multiple placeholder="请选择好友">
            <el-option v-for="friend in friends" :key="friend.uid" :label="friend.nickname || friend.phone" :value="friend.uid" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="选择数字员工">
          <el-select v-model="groupForm.de_ids" multiple placeholder="请选择数字员工">
            <el-option v-for="de in digitalEmployees" :key="de.id" :label="de.name" :value="de.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showCreateModal = false">取消</el-button>
        <el-button type="primary" @click="createGroup">创建</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { chatApi, deApi } from '../api'

const router = useRouter()
const groups = ref([])
const friends = ref([])
const digitalEmployees = ref([])

const showCreateModal = ref(false)
const groupForm = reactive({
  name: '',
  member_ids: [],
  de_ids: []
})

const loadGroups = async () => {
  try {
    const response = await chatApi.listSessions()
    if (response.code === 0) {
      groups.value = response.data.list.filter(g => g.type === 'group')
    }
  } catch (error) {
    console.error('加载群组失败:', error)
  }
}

const loadFriends = async () => {
  try {
    const response = await chatApi.getFriends()
    if (response.code === 0) {
      friends.value = Array.isArray(response.data?.list) ? response.data.list : []
    }
  } catch (error) {
    console.error('加载好友失败:', error)
  }
}

const loadDigitalEmployees = async () => {
  try {
    const response = await deApi.list({ page: 1, page_size: 50 })
    if (response.code === 0) {
      digitalEmployees.value = Array.isArray(response.data?.list) ? response.data.list : []
    }
  } catch (error) {
    console.error('加载数字员工失败:', error)
  }
}

const createGroup = async () => {
  if (!groupForm.name.trim()) {
    alert('请输入群聊名称')
    return
  }
  
  try {
    const response = await chatApi.createSession({
      type: 'group',
      name: groupForm.name,
      member_ids: groupForm.member_ids,
      de_ids: groupForm.de_ids
    })
    if (response.code === 0) {
      showCreateModal.value = false
      groupForm.name = ''
      groupForm.member_ids = []
      groupForm.de_ids = []
      await loadGroups()
      alert('群聊创建成功')
    }
  } catch (error) {
    console.error('创建群聊失败:', error)
    alert('创建群聊失败')
  }
}

const joinGroup = (group) => {
  alert(`已加入群聊: ${group.name}`)
}

const enterGroupChat = (group) => {
  router.push('/chat')
}

onMounted(() => {
  loadGroups()
  loadFriends()
  loadDigitalEmployees()
})
</script>

<style scoped>
.groups-container {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 20px;
}

.groups-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.groups-header h2 {
  margin: 0;
  font-size: 24px;
}

.groups-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-top: 20px;
}

.group-item {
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
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 18px;
  margin-right: 15px;
}

.group-info {
  flex: 1;
}

.group-name {
  font-size: 16px;
  font-weight: 500;
  margin-bottom: 4px;
}

.group-meta {
  font-size: 14px;
  color: #999;
}
</style>