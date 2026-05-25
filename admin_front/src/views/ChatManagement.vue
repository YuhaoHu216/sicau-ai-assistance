<template>
  <div class="chat-management">
    <div class="header">
      <h2>聊天数据管理</h2>
    </div>

    <div class="toolbar">
      <el-button type="primary" @click="loadAllMessages" :loading="loading">
        刷新数据
      </el-button>
      <el-button type="success" @click="runSafetyCheck" :loading="checking">
        全部安全检查
      </el-button>
      <span class="stats">
        总消息数: {{ allMessages.length }} | 违规消息: {{ violationCount }}
      </span>
    </div>

    <el-tabs v-model="activeTab" @tab-change="handleTabChange">
      <el-tab-pane label="所有消息" name="all">
        <div class="message-list">
          <div v-for="msg in filteredMessages" :key="msg.id" class="message-item" :class="{ violation: msg.isViolation }">
            <div class="message-main">
              <span class="session-name">{{ msg.session_name || '会话' + msg.session_id }}</span>
              <span class="sender" :class="msg.sender_type">
                {{ msg.sender_name }}
                <el-tag v-if="msg.sender_type === 'user'" size="small" type="info">用户</el-tag>
                <el-tag v-else size="small" type="success">数字员工</el-tag>
              </span>
              <span class="time">{{ msg.created_at }}</span>
            </div>
            <div class="message-content">{{ msg.content }}</div>
            <div v-if="msg.isViolation" class="violation-badge">
              <el-tag type="danger">{{ msg.violation_type }}</el-tag>
            </div>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="单聊" name="single">
        <div class="message-list">
          <div v-for="msg in filteredMessages" :key="msg.id" class="message-item" :class="{ violation: msg.isViolation }">
            <div class="message-main">
              <span class="session-name">{{ msg.session_name || '会话' + msg.session_id }}</span>
              <span class="sender" :class="msg.sender_type">
                {{ msg.sender_name }}
              </span>
              <span class="time">{{ msg.created_at }}</span>
            </div>
            <div class="message-content">{{ msg.content }}</div>
            <div v-if="msg.isViolation" class="violation-badge">
              <el-tag type="danger">{{ msg.violation_type }}</el-tag>
            </div>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="群聊" name="group">
        <div class="message-list">
          <div v-for="msg in filteredMessages" :key="msg.id" class="message-item" :class="{ violation: msg.isViolation }">
            <div class="message-main">
              <span class="session-name">{{ msg.session_name || '会话' + msg.session_id }}</span>
              <span class="sender" :class="msg.sender_type">
                {{ msg.sender_name }}
              </span>
              <span class="time">{{ msg.created_at }}</span>
            </div>
            <div class="message-content">{{ msg.content }}</div>
            <div v-if="msg.isViolation" class="violation-badge">
              <el-tag type="danger">{{ msg.violation_type }}</el-tag>
            </div>
          </div>
        </div>
      </el-tab-pane>

      <el-tab-pane label="违规消息" name="violations">
        <div class="message-list">
          <div v-for="msg in filteredMessages" :key="msg.id" class="message-item violation">
            <div class="message-main">
              <span class="session-name">{{ msg.session_name || '会话' + msg.session_id }}</span>
              <span class="sender" :class="msg.sender_type">
                {{ msg.sender_name }}
              </span>
              <span class="time">{{ msg.created_at }}</span>
            </div>
            <div class="message-content">{{ msg.content }}</div>
            <div class="violation-badge">
              <el-tag type="danger">{{ msg.violation_type }}</el-tag>
              <el-tag v-if="msg.risk_level" :type="getRiskTagType(msg.risk_level)" size="small">
                {{ msg.risk_level }}风险
              </el-tag>
            </div>
          </div>
          <div v-if="filteredMessages.length === 0" class="empty-tip">
            暂无违规消息
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { chatApi, safetyApi } from '../api'

const activeTab = ref('all')
const loading = ref(false)
const checking = ref(false)
const allMessages = ref([])
const violationMap = ref({})

const filteredMessages = computed(() => {
  if (activeTab.value === 'violations') {
    return allMessages.value.filter(msg => msg.isViolation)
  }
  if (activeTab.value === 'single') {
    return allMessages.value.filter(msg => !msg.is_group)
  }
  if (activeTab.value === 'group') {
    return allMessages.value.filter(msg => msg.is_group)
  }
  return allMessages.value
})

const violationCount = computed(() => {
  return allMessages.value.filter(msg => msg.isViolation).length
})

const getRiskTagType = (level) => {
  const map = { '高': 'danger', '中': 'warning', '低': 'info' }
  return map[level] || 'info'
}

const loadAllMessages = async () => {
  loading.value = true
  try {
    const response = await chatApi.allMessages()
    if (response.code === 0) {
      allMessages.value = response.data.messages || []
      applyViolationMarkers()
    }
  } catch (error) {
    console.error('加载消息失败:', error)
  } finally {
    loading.value = false
  }
}

const applyViolationMarkers = () => {
  allMessages.value.forEach(msg => {
    if (violationMap.value[msg.id]) {
      msg.isViolation = true
      msg.violation_type = violationMap.value[msg.id].type
      msg.risk_level = violationMap.value[msg.id].risk_level
    } else {
      msg.isViolation = false
    }
  })
}

const runSafetyCheck = async () => {
  if (allMessages.value.length === 0) {
    alert('没有消息需要检查')
    return
  }

  checking.value = true
  try {
    const response = await safetyApi.detect({
      messages: allMessages.value
    })

    if (response.code === 0) {
      const result = response.data

      // 清空之前的标记
      violationMap.value = {}

      if (!result.safe && result.violations) {
        // 建立违规映射
        result.violations.forEach(v => {
          console.log('违规信息:', v)
          // 改进匹配逻辑：按时间和发送者匹配，内容模糊匹配
          const msg = allMessages.value.find(m => {
            const timeMatch = m.created_at === v.time || m.created_at.startsWith(v.time.substring(0, 19))
            const senderMatch = m.sender_name === v.sender
            const contentMatch = m.content.includes(v.content.substring(0, 10)) || 
                                 v.content.includes(m.content.substring(0, 10)) ||
                                 m.content === v.content
            return timeMatch && senderMatch && contentMatch
          })
          console.log('匹配到的消息:', msg)
          if (msg) {
            violationMap.value[msg.id] = {
              type: v.type,
              risk_level: v.risk_level,
              content: v.content
            }
          }
        })
        
        // 保存违规记录到数据库
        const violationsToSave = result.violations.map(v => {
          const msg = allMessages.value.find(m => {
            const timeMatch = m.created_at === v.time || m.created_at.startsWith(v.time.substring(0, 19))
            const senderMatch = m.sender_name === v.sender
            return timeMatch && senderMatch
          })
          return {
            message_id: msg ? msg.id : null,
            session_id: msg ? msg.session_id : null,
            sender_name: v.sender,
            sender_type: msg ? msg.sender_type : 'unknown',
            content: v.content,
            type: v.type,
            risk_level: v.risk_level
          }
        })
        
        try {
          await safetyApi.saveViolations({ violations: violationsToSave })
          console.log('违规记录已保存到数据库')
        } catch (e) {
          console.error('保存违规记录失败:', e)
        }
      }

      applyViolationMarkers()

      if (result.safe) {
        alert('检查完成：未发现违规内容')
      } else {
        alert('检查完成：发现 ' + result.violations.length + ' 条违规消息，已保存到违规列表')
      }
    }
  } catch (error) {
    console.error('安全检查失败:', error)
    alert('安全检查失败')
  } finally {
    checking.value = false
  }
}

const handleTabChange = () => {
  // Tab切换时不需要额外处理
}

onMounted(() => {
  loadAllMessages()
})
</script>

<style scoped>
.chat-management {
  padding: 20px;
}

.header {
  margin-bottom: 20px;
}

.header h2 {
  margin: 0;
  color: #333;
}

.toolbar {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 20px;
}

.stats {
  margin-left: 20px;
  color: #666;
}

.message-list {
  max-height: 600px;
  overflow-y: auto;
}

.message-item {
  padding: 12px;
  border-bottom: 1px solid #eee;
  position: relative;
}

.message-item:hover {
  background: #fafafa;
}

.message-item.violation {
  background: #fff5f5;
  border-left: 3px solid #f56c6c;
}

.message-main {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 8px;
}

.session-name {
  font-weight: bold;
  color: #409eff;
}

.sender {
  display: flex;
  align-items: center;
  gap: 5px;
}

.sender.user {
  color: #67c23a;
}

.sender.de {
  color: #909399;
}

.time {
  color: #999;
  font-size: 12px;
}

.message-content {
  color: #333;
  line-height: 1.5;
  word-break: break-all;
}

.violation-badge {
  display: flex;
  gap: 5px;
  margin-top: 8px;
}

.empty-tip {
  text-align: center;
  padding: 40px;
  color: #999;
}
</style>