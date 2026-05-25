<template>
  <div class="chat-container">
    <div class="sidebar">
      <div class="sidebar-header">
        <h1 class="logo">川小农通讯</h1>
      </div>
      
      <div class="sidebar-menu">
        <div 
          :class="['menu-item', { active: activeTab === 'messages' }]"
          @click="activeTab = 'messages'"
        >
          <el-icon><Message /></el-icon>
          <span>会话</span>
        </div>
        <div 
          :class="['menu-item', { active: activeTab === 'friends' }]"
          @click="activeTab = 'friends'"
        >
          <el-icon><User /></el-icon>
          <span>联系人</span>
        </div>
        <div 
          :class="['menu-item', { active: activeTab === 'groups' }]"
          @click="activeTab = 'groups'"
        >
          <el-icon><User /></el-icon>
          <span>群组</span>
        </div>
        <div 
          :class="['menu-item', { active: activeTab === 'settings' }]"
          @click="activeTab = 'settings'"
        >
          <el-icon><Setting /></el-icon>
          <span>设置</span>
        </div>
      </div>
      
      <div class="sidebar-footer">
        <div class="footer-item">
          <el-icon><QuestionFilled /></el-icon>
          <span>帮助中心</span>
        </div>
        <div class="footer-item logout" @click="handleLogout">
          <el-icon><SwitchButton /></el-icon>
          <span>退出登录</span>
        </div>
      </div>
    </div>

    <div class="main-content">
      <div class="main-header">
        <div class="header-left">
          <h2>我的联系人</h2>
        </div>
        <div class="header-right">
          <span class="online-status">
            <span class="status-dot"></span>
            状态：在线
          </span>
          <el-input 
            v-model="searchKeyword" 
            placeholder="搜索联系人、备注、个性签名..." 
            size="small"
            class="search-input"
            clearable
          />
          <el-button type="primary" class="add-friend-btn">
            <el-icon><Plus /></el-icon>
            添加好友
          </el-button>
        </div>
      </div>

      <div class="content-body" v-if="activeTab === 'friends'">
        <div class="contacts-tabs">
          <el-button 
            :class="['tab-btn', { active: contactsTab === 'online' }]" 
            @click="contactsTab = 'online'"
          >
            在线
          </el-button>
          <el-button 
            :class="['tab-btn', { active: contactsTab === 'all' }]" 
            @click="contactsTab = 'all'"
          >
            全部
          </el-button>
        </div>

        <div v-if="recentContacts.length > 0" class="section">
          <div class="section-header">
            <span class="section-title">最近联系人</span>
          </div>
          <div class="contact-item" v-for="contact in recentContacts" :key="contact.id" @click="startChat(contact)">
            <div class="contact-avatar">
              <el-avatar :size="40" :src="contact.avatar">{{ contact.name?.charAt(0) || 'U' }}</el-avatar>
              <span class="status-indicator online"></span>
            </div>
            <div class="contact-info">
              <span class="contact-name">{{ contact.name }}</span>
              <span class="contact-desc">{{ contact.desc }}</span>
            </div>
            <div class="contact-action">
              <el-button size="small" @click.stop="startChat(contact)">聊天</el-button>
            </div>
          </div>
        </div>

        <div v-if="digitalEmployees.length > 0" class="section">
          <div class="section-header">
            <span class="section-title">数字员工</span>
          </div>
          <div 
            v-for="de in digitalEmployees" 
            :key="'de-' + de.id"
            class="de-card"
            @click="startChatWithDE(de)"
          >
            <div class="de-card-header">
              <div class="de-avatar-wrapper">
                <el-avatar :size="45" :src="de.avatar">{{ de.name?.charAt(0) || 'D' }}</el-avatar>
                <span class="status-indicator online"></span>
              </div>
              <div class="de-info">
                <span class="de-name">{{ de.name }}</span>
                <span class="de-desc">{{ de.description || '数字员工' }}</span>
              </div>
              <div class="de-meta">
                <span class="status-badge">24/7 在线</span>
              </div>
              <div class="de-action">
                <el-button size="small">聊天</el-button>
              </div>
            </div>
          </div>
        </div>

        <div v-if="friends.length > 0" class="section">
          <div class="section-header">
            <span class="section-title">我的好友</span>
          </div>
          <div class="contact-item" v-for="friend in friends" :key="friend.uid" @click="startChat(friend)">
            <div class="contact-avatar">
              <el-avatar :size="40" :src="friend.avatar">{{ friend.nickname?.charAt(0) || 'U' }}</el-avatar>
              <span class="status-indicator online"></span>
            </div>
            <div class="contact-info">
              <span class="contact-name">{{ friend.nickname || friend.phone }}</span>
              <span class="contact-desc">{{ friend.signature || '暂无个性签名' }}</span>
            </div>
            <div class="contact-action">
              <el-button size="small" @click.stop="startChat(friend)">聊天</el-button>
            </div>
          </div>
          <div class="more-contacts">
            <span>查看更多联系人</span>
          </div>
        </div>
      </div>

      <div class="content-body" v-else-if="activeTab === 'messages'">
        <div class="session-list-container">
          <div 
            v-for="session in sessions" 
            :key="session.id"
            :class="['session-item', { active: currentSession?.id === session.id, 'is-group': session.type === 'group' }]"
            @click="selectSession(session)"
          >
            <div class="session-avatar">
              <el-avatar :size="45" :src="session.avatar">
                {{ session.type === 'group' ? '群' : (session.name?.charAt(0) || 'U') }}
              </el-avatar>
              <span v-if="session.unread" class="unread-badge">{{ session.unread }}</span>
              <span v-if="session.type === 'group'" class="group-badge">群</span>
            </div>
            <div class="session-info">
              <div class="session-top">
                <span class="session-name">{{ session.name || '未命名' }}</span>
                <span class="session-time">{{ formatTime(session.updated_at) }}</span>
              </div>
              <span class="session-preview">{{ truncateText(session.last_message || '暂无消息') }}</span>
            </div>
            <div class="session-actions">
              <el-button 
                size="small" 
                icon="Delete" 
                type="danger" 
                @click.stop="deleteSessionById(session.id)"
                class="delete-btn"
              >
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
          </div>
          <div v-if="sessions.length === 0" class="empty-state">
            <el-icon class="empty-icon"><Message /></el-icon>
            <p>暂无消息</p>
          </div>
        </div>

        <div class="chat-panel" v-if="currentSession">
          <div class="chat-panel-header">
            <div class="panel-header-left">
              <el-avatar :size="40" :src="currentSession.avatar">{{ currentSession.name?.charAt(0) || 'U' }}</el-avatar>
              <div class="panel-title">
                <h3>{{ currentSession.name || '未命名' }}</h3>
                <span class="online-text">在线</span>
              </div>
            </div>
            <div class="panel-header-right">
              <el-button size="small" @click="showProfile">查看资料</el-button>
            </div>
          </div>

          <div class="message-list" ref="messageList">
            <div 
              v-for="msg in messages" 
              :key="msg.id" 
              :class="['message-item', { 'is-user': msg.sender_id == currentUserId }]"
            >
              <div class="message-avatar">
                <el-avatar :size="36" :src="msg.avatar">{{ msg.sender_name?.charAt(0) || 'U' }}</el-avatar>
              </div>
              <div class="message-bubble">
                <div class="message-content">
                  <p>{{ msg.content }}</p>
                </div>
                <div class="message-footer">
                  <span class="message-time">{{ formatTime(msg.created_at) }}</span>
                  <div class="message-actions" v-if="msg.sender_id == currentUserId">
                    <el-button link size="small" @click="editMessage(msg)">编辑</el-button>
                    <el-button link size="small" type="danger" @click="recallMessage(msg)">撤回</el-button>
                  </div>
                </div>
              </div>
            </div>
            <div v-if="isTyping" class="typing-indicator">
              <el-icon class="is-loading"><Loading /></el-icon>
              <span>正在输入...</span>
            </div>
          </div>

          <div class="chat-input-area">
            <el-input 
              v-model="inputMessage" 
              type="textarea"
              :rows="2"
              placeholder="输入消息..." 
              @keydown.enter.ctrl="sendMessage"
              :disabled="isTyping"
            />
            <div class="input-actions">
              <span class="tip-text">Ctrl+Enter 发送</span>
              <el-button type="primary" @click="sendMessage" :disabled="!inputMessage.trim() || isTyping">
                发送
              </el-button>
            </div>
          </div>
        </div>

        <div class="chat-empty" v-else>
          <el-icon class="empty-icon"><Message /></el-icon>
          <p>选择一个对话开始聊天</p>
        </div>
      </div>

      <div class="content-body" v-else-if="activeTab === 'groups'">
        <div class="groups-header">
          <h3>群组列表</h3>
          <el-button type="primary" @click="showCreateGroupModal = true">创建群聊</el-button>
        </div>
        <div class="groups-list">
          <div 
            v-for="group in groups" 
            :key="group.id"
            class="group-card"
            @click="enterGroupChat(group)"
          >
            <div class="group-avatar">
              <span>{{ group.name?.charAt(0) || '群' }}</span>
            </div>
            <div class="group-info">
              <span class="group-name">{{ group.name || '未命名群' }}</span>
              <span class="group-meta">{{ group.member_count || 0 }} 名成员</span>
            </div>
            <div class="group-action">
              <el-button size="small">进入</el-button>
            </div>
          </div>
        </div>
      </div>

      <div class="content-body" v-else-if="activeTab === 'settings'">
        <div class="settings-container">
          <h3>个人设置</h3>
          <el-form :model="userForm" label-width="120px">
            <el-form-item label="昵称">
              <el-input v-model="userForm.nickname" />
            </el-form-item>
            <el-form-item label="手机号">
              <el-input v-model="userForm.phone" disabled />
            </el-form-item>
            <el-form-item label="个性签名">
              <el-input v-model="userForm.signature" type="textarea" :rows="3" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveSettings">保存设置</el-button>
            </el-form-item>
          </el-form>
        </div>
      </div>
    </div>

    <el-dialog v-model="showEditModal" title="编辑消息" width="400px">
      <el-input v-model="editContent" type="textarea" :rows="3" />
      <template #footer>
        <el-button @click="showEditModal = false">取消</el-button>
        <el-button type="primary" @click="confirmEdit">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showAddFriendModal" title="添加好友" width="400px">
      <el-form :model="addFriendForm">
        <el-form-item label="手机号">
          <el-input v-model="addFriendForm.phone" placeholder="请输入好友手机号" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddFriendModal = false">取消</el-button>
        <el-button type="primary" @click="confirmAddFriend">添加好友</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showCreateGroupModal" title="创建群聊" width="600px">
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
      <template #footer>
        <el-button @click="showCreateGroupModal = false">取消</el-button>
        <el-button type="primary" @click="createGroup">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick, computed } from 'vue'
import { ElMessage } from 'element-plus'

import { useRouter } from 'vue-router'
import { chatApi, userApi, deApi } from '../api'
import { 
  Message, 
  User, 
  Setting, 
  QuestionFilled, 
  SwitchButton, 
  Plus, 
  Loading,
  Delete
} from '@element-plus/icons-vue'

const router = useRouter()

const activeTab = ref('friends')
const contactsTab = ref('online')
const searchKeyword = ref('')

const sessions = ref([])
const friends = ref([])
const digitalEmployees = ref([])
const groups = ref([])
const recentContacts = ref([
  { id: 1, name: '张三', desc: '最近工作', avatar: '' }
])

const currentSession = ref(null)
const messages = ref([])
const inputMessage = ref('')
const isTyping = ref(false)
const showEditModal = ref(false)
const editContent = ref('')
const editingMsgId = ref(null)
const messageList = ref(null)

const showAddFriendModal = ref(false)
const showCreateGroupModal = ref(false)

const addFriendForm = reactive({
  phone: ''
})

const groupForm = reactive({
  name: '',
  member_ids: [],
  de_ids: []
})

const userForm = reactive({
  nickname: '',
  phone: '',
  signature: ''
})

const currentUserId = computed(() => {
  const user = localStorage.getItem('user')
  return user ? JSON.parse(user).uid : null
})

const loadSessions = async () => {
  try {
    const response = await chatApi.listSessions()
    if (response.code === 0) {
      sessions.value = response.data || []
    }
  } catch (error) {
    console.error('加载会话失败:', error)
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
    friends.value = []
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
    digitalEmployees.value = []
  }
}

const loadGroups = async () => {
  try {
    const response = await chatApi.listSessions()
    if (response.code === 0) {
      const sessions = Array.isArray(response.data) ? response.data : (response.data?.list || [])
      groups.value = sessions.filter(g => g.type === 'group')
    }
  } catch (error) {
    console.error('加载群组失败:', error)
  }
}

const loadUserInfo = async () => {
  try {
    const response = await userApi.info()
    if (response.code === 0) {
      const user = response.data
      userForm.nickname = user.nickname || ''
      userForm.phone = user.phone || ''
      userForm.signature = user.signature || ''
    }
  } catch (error) {
    console.error('加载用户信息失败:', error)
  }
}

const selectSession = async (session) => {
  currentSession.value = session
  await loadMessages(session.id)
}

const loadMessages = async (sessionId) => {
  try {
    const response = await chatApi.getMessages({ session_id: sessionId })
    if (response.code === 0) {
      messages.value = Array.isArray(response.data?.list) ? response.data.list : []
      await nextTick(() => {
        scrollToBottom()
      })
    }
  } catch (error) {
    console.error('加载消息失败:', error)
  }
}

const sendMessage = async () => {
  if (!inputMessage.value.trim() || !currentSession.value) return
  
  const message = inputMessage.value.trim()
  inputMessage.value = ''
  
  messages.value.push({
    id: Date.now(),
    session_id: currentSession.value.id,
    sender_id: currentUserId.value,
    sender_name: '我',
    content: message,
    created_at: new Date().toISOString()
  })
  
  isTyping.value = true
  await nextTick(() => {
    scrollToBottom()
  })
  
  try {
    const response = await chatApi.sendMessage({
      session_id: currentSession.value.id,
      content: message
    })
    if (response.code === 0) {
      await loadMessages(currentSession.value.id)
      await loadSessions()
    }
  } catch (error) {
    console.error('发送消息失败:', error)
  } finally {
    isTyping.value = false
  }
}

const startChat = async (friend) => {
  try {
    const response = await chatApi.getOrCreateSingleSession({
      target_user_id: friend.uid || friend.id
    })
    if (response.code === 0) {
      const sessionId = response.data.session_id
      await loadSessions()
      const session = sessions.value.find(s => s.id === sessionId)
      if (session) {
        activeTab.value = 'messages'
        await selectSession(session)
      }
    }
  } catch (error) {
    console.error('创建会话失败:', error)
  }
}

const startChatWithDE = async (de) => {
  try {
    const response = await chatApi.createSession({
      type: 'single_de',
      de_id: de.id
    })
    if (response.code === 0) {
      const sessionId = response.data.session_id
      await loadSessions()
      const session = sessions.value.find(s => s.id === sessionId)
      if (session) {
        activeTab.value = 'messages'
        await selectSession(session)
      }
    }
  } catch (error) {
    console.error('创建会话失败:', error)
  }
}


const confirmEdit = async () => {
  if (!editContent.value.trim()) return
  
  try {
    const response = await chatApi.updateMessage({
      msg_id: editingMsgId.value,
      content: editContent.value.trim()
    })
    if (response.code === 0) {
      await loadMessages(currentSession.value.id)
      showEditModal.value = false
    }
  } catch (error) {
    console.error('编辑消息失败:', error)
  }
}

const deleteMessage = async (msgId) => {
  if (!confirm('确定撤回该消息吗？')) return
  
  try {
    const response = await chatApi.deleteMessage({ id: msgId })
    if (response.code === 0) {
      await loadMessages(currentSession.value.id)
    }
  } catch (error) {
    console.error('撤回消息失败:', error)
  }
}

const deleteSessionById = async (sessionId) => {
  if (!confirm('确定删除该会话吗？')) return
  
  try {
    const response = await chatApi.deleteSession({ session_id: sessionId })
    if (response.code === 0) {
      await loadSessions()
      if (currentSession.value?.id === sessionId) {
        currentSession.value = null
        messages.value = []
      }
    }
  } catch (error) {
    console.error('删除会话失败:', error)
  }
}

const confirmAddFriend = async () => {
  if (!addFriendForm.phone.trim()) {
    alert('请输入手机号')
    return
  }
  
  try {
    const response = await chatApi.addFriend({
      friend_phone: addFriendForm.phone.trim()
    })
    if (response.code === 0) {
      alert('添加好友成功')
      showAddFriendModal.value = false
      addFriendForm.phone = ''
      await loadFriends()
    } else {
      alert(response.msg || '添加好友失败')
    }
  } catch (error) {
    console.error('添加好友失败:', error)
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
      showCreateGroupModal.value = false
      groupForm.name = ''
      groupForm.member_ids = []
      groupForm.de_ids = []
      await loadGroups()
      activeTab.value = 'groups'
      alert('群聊创建成功')
    }
  } catch (error) {
    console.error('创建群聊失败:', error)
  }
}

const enterGroupChat = async (group) => {
  activeTab.value = 'messages'
  await loadSessions()
  const session = sessions.value.find(s => s.id === group.id)
  if (session) {
    selectSession(session)
  }
}

const saveSettings = async () => {
  try {
    const response = await userApi.update(userForm)
    if (response.code === 0) {
      alert('保存成功')
    }
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const goToAnalysis = () => {
  router.push('/analysis')
}

const handleLogout = () => {
  if (confirm('确定退出登录吗？')) {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    router.push('/')
  }
}

const scrollToBottom = () => {
  if (messageList.value) {
    messageList.value.scrollTop = messageList.value.scrollHeight
  }
}

const truncateText = (text, maxLength = 20) => {
  if (!text) return ''
  if (text.length <= maxLength) return text
  return text.slice(0, maxLength) + '...'
}

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`
  return `${date.getMonth() + 1}/${date.getDate()}`
}

const showProfile = () => {
  if (!currentSession.value) return
  
  if (currentSession.value.type === 'group') {
    ElMessage.info(`群聊名称: ${currentSession.value.name}\n成员数量: ${currentSession.value.member_count || 0}人`)
  } else {
    ElMessage.info(`会话名称: ${currentSession.value.name}`)
  }
}

const editMessage = async (msg) => {
  if (!msg || msg.sender_id != currentUserId.value) return
  
  const newContent = prompt('请输入新内容:', msg.content)
  if (newContent !== null && newContent.trim() !== msg.content) {
    try {
      await chatApi.updateMessage(msg.id, { content: newContent.trim() })
      msg.content = newContent.trim()
      ElMessage.success('编辑成功')
    } catch (error) {
      ElMessage.error('编辑失败')
    }
  }
}

const recallMessage = async (msg) => {
  if (!msg || msg.sender_id != currentUserId.value) return
  
  if (confirm('确定要撤回这条消息吗?')) {
    try {
      await chatApi.deleteMessage({ id: msg.id })
      const index = messages.value.findIndex(m => m.id === msg.id)
      if (index > -1) {
        messages.value.splice(index, 1)
      }
      ElMessage.success('撤回成功')
    } catch (error) {
      console.error('撤回失败:', error)
      ElMessage.error('撤回失败')
    }
  }
}

onMounted(() => {
  loadSessions()
  loadFriends()
  loadDigitalEmployees()
  loadGroups()
  loadUserInfo()
})
</script>

<style scoped>
.chat-container {
  display: flex;
  height: 100vh;
  background: #f5f7fa;
}

.sidebar {
  width: 200px;
  background: #fff;
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.05);
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #eee;
}

.logo {
  font-size: 18px;
  font-weight: 600;
  color: #1e3a8a;
  margin: 0;
}

.sidebar-menu {
  flex: 1;
  padding: 10px 0;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 20px;
  cursor: pointer;
  transition: all 0.2s;
  color: #666;
}

.menu-item:hover {
  background: #f5f7fa;
}

.menu-item.active {
  background: #e6f7ff;
  color: #1890ff;
  border-left: 3px solid #1890ff;
}

.sidebar-footer {
  padding: 10px 0;
  border-top: 1px solid #eee;
}

.footer-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 20px;
  cursor: pointer;
  color: #999;
  font-size: 14px;
}

.footer-item:hover {
  background: #f5f7fa;
}

.footer-item.logout:hover {
  color: #f5222d;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
}

.main-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 30px;
  background: #fff;
  border-bottom: 1px solid #eee;
}

.main-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.online-status {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #67c23a;
}

.status-dot {
  width: 8px;
  height: 8px;
  background: #67c23a;
  border-radius: 50%;
}

.search-input {
  width: 250px;
}

.add-friend-btn {
  display: flex;
  align-items: center;
  gap: 5px;
}

.content-body {
  flex: 1;
  padding: 20px 30px;
  overflow-y: auto;
}

.contacts-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.tab-btn {
  padding: 8px 20px;
  border-radius: 20px;
  border: none;
  background: #fff;
  cursor: pointer;
}

.tab-btn.active {
  background: #667eea;
  color: #fff;
}

.section {
  margin-bottom: 30px;
}

.section-header {
  padding: 10px 0;
  margin-bottom: 10px;
}

.section-title {
  font-size: 13px;
  font-weight: 600;
  color: #666;
}

.contact-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: #fff;
  border-radius: 12px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.2s;
}

.contact-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.contact-avatar {
  position: relative;
}

.status-indicator {
  position: absolute;
  bottom: 2px;
  right: 2px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  border: 2px solid #fff;
}

.status-indicator.online {
  background: #67c23a;
}

.contact-info {
  flex: 1;
}

.contact-name {
  display: block;
  font-weight: 500;
  font-size: 15px;
  margin-bottom: 4px;
}

.contact-desc {
  font-size: 13px;
  color: #999;
}

.contact-action {
  margin-left: auto;
}

.de-card {
  background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
  border-radius: 12px;
  padding: 15px;
  margin-bottom: 15px;
  box-shadow: 0 4px 12px rgba(30, 58, 138, 0.3);
}

.de-card-header {
  display: flex;
  align-items: center;
  gap: 15px;
}

.de-avatar-wrapper {
  position: relative;
}

.de-info {
  flex: 1;
}

.de-name {
  display: block;
  font-weight: 600;
  font-size: 15px;
  color: #fff;
  margin-bottom: 4px;
}

.de-desc {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.8);
}

.de-meta {
  display: flex;
  align-items: center;
}

.status-badge {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
}

.de-action {
  margin-left: auto;
}

.de-action .el-button {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: #fff;
}

.de-action .el-button:hover {
  background: rgba(255, 255, 255, 0.3);
}

.more-contacts {
  text-align: center;
  padding: 15px;
  color: #999;
  font-size: 14px;
  cursor: pointer;
}

.more-contacts:hover {
  color: #667eea;
}

.session-list-container {
  width: 350px;
  float: left;
  height: calc(100vh - 180px);
  overflow-y: auto;
  padding-right: 20px;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: #fff;
  border-radius: 12px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.2s;
}

.session-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.session-item.active {
  background: #e6f7ff;
}

.session-item.is-group {
  border-left: 4px solid #667eea;
  background: linear-gradient(90deg, #f5f7fa 0%, #fff 10%);
}

.session-item.is-group .session-avatar .el-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.group-badge {
  position: absolute;
  top: -8px;
  left: -8px;
  background: #667eea;
  color: #fff;
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 8px;
}

.session-avatar {
  position: relative;
}

.unread-badge {
  position: absolute;
  top: -5px;
  right: -5px;
  background: #f5222d;
  color: #fff;
  font-size: 12px;
  padding: 2px 6px;
  border-radius: 10px;
}

.session-info {
  flex: 1;
  min-width: 0;
}

.session-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.session-name {
  font-weight: 500;
  font-size: 14px;
}

.session-time {
  font-size: 12px;
  color: #999;
}

.session-preview {
  font-size: 13px;
  color: #999;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.session-actions {
  opacity: 0;
  transition: opacity 0.2s;
}

.session-item:hover .session-actions {
  opacity: 1;
}

.delete-btn {
  padding: 4px 8px;
  font-size: 12px;
}

.delete-btn:hover {
  background: #f5222d;
  border-color: #f5222d;
}

.chat-panel {
  margin-left: 370px;
  display: flex;
  flex-direction: column;
  height: calc(100vh - 180px);
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.chat-panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  border-bottom: 1px solid #eee;
}

.panel-header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.panel-title h3 {
  margin: 0;
  font-size: 16px;
}

.online-text {
  font-size: 12px;
  color: #67c23a;
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #fafafa;
}

.message-item {
  margin-bottom: 16px;
  display: flex;
  align-items: flex-start;
}

.message-item.is-user {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
  margin-right: 12px;
}

.message-item.is-user .message-avatar {
  margin-right: 0;
  margin-left: 12px;
}

.message-bubble {
  display: flex;
  flex-direction: column;
  max-width: 70%;
}

.message-content {
  background: #fff;
  padding: 12px 16px;
  border-radius: 0 12px 12px 12px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.message-item.is-user .message-content {
  background: #1890ff;
  color: #fff;
  border-radius: 12px 0 12px 12px;
}

.message-content p {
  margin: 0;
  line-height: 1.6;
  word-break: break-word;
}

.message-footer {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
}

.message-time {
  font-size: 11px;
  color: #ccc;
}

.message-item.is-user .message-time {
  color: rgba(255, 255, 255, 0.6);
}

.message-actions {
  display: flex;
  gap: 8px;
}

.typing-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: #fff;
  border-radius: 0 12px 12px 12px;
  width: fit-content;
}

.chat-input-area {
  padding: 15px 20px;
  border-top: 1px solid #eee;
}

.input-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
}

.tip-text {
  font-size: 12px;
  color: #999;
}

.chat-empty {
  margin-left: 370px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: calc(100vh - 180px);
  color: #999;
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 20px;
  color: #ccc;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

.groups-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.groups-header h3 {
  margin: 0;
  font-size: 18px;
}

.groups-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.group-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: #fff;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.group-card:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.group-avatar {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 18px;
  font-weight: 600;
}

.group-info {
  flex: 1;
}

.group-name {
  display: block;
  font-weight: 500;
  font-size: 15px;
  margin-bottom: 4px;
}

.group-meta {
  font-size: 13px;
  color: #999;
}

.group-action {
  margin-left: auto;
}

.settings-container {
  max-width: 500px;
  background: #fff;
  padding: 30px;
  border-radius: 12px;
}

.settings-container h3 {
  margin-bottom: 20px;
  font-size: 18px;
}
</style>
