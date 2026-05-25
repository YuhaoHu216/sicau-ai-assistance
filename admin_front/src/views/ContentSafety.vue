<template>
  <div class="safety-container">
    <div class="header">
      <h2>聊天内容安全检测</h2>
    </div>

    <!-- 查询条件 -->
    <div class="query-section">
      <div class="time-range">
        <el-date-picker
          v-model="startTime"
          type="datetime"
          placeholder="开始时间"
          value-format="yyyy-MM-dd HH:mm:ss"
        />
        <span class="separator">至</span>
        <el-date-picker
          v-model="endTime"
          type="datetime"
          placeholder="结束时间"
          value-format="yyyy-MM-dd HH:mm:ss"
        />
      </div>
      <el-button type="primary" @click="loadMessages" :loading="loading">
        查询消息
      </el-button>
      <el-button type="success" @click="startDetection" :loading="detecting" :disabled="!messages.length">
        AI分析
      </el-button>
    </div>

    <!-- 消息列表 -->
    <div class="messages-section">
      <div class="section-header">
        <span>消息列表</span>
        <span class="count">共 {{ messages.length }} 条</span>
      </div>
      <div class="messages-list">
        <div
          v-for="(msg, index) in messages"
          :key="index"
          class="message-item"
          :class="{ violation: detectedViolations[index] }"
        >
          <div class="message-time">{{ msg.created_at }}</div>
          <div class="message-sender" :class="msg.sender_type">
            {{ msg.sender_name }} ({{ msg.sender_type === 'user' ? '用户' : '数字员工' }})
          </div>
          <div class="message-content">{{ msg.content }}</div>
          <div v-if="detectedViolations[index]" class="violation-tag">
            {{ detectedViolations[index].type }}
          </div>
        </div>
      </div>
    </div>

    <!-- 检测结果 -->
    <div v-if="detectionResult" class="result-section">
      <div class="section-header">
        <span>检测结果</span>
      </div>
      <div class="result-content">
        <div v-if="detectionResult.safe" class="result-safe">
          <el-icon class="success-icon"><CheckCircle /></el-icon>
          <span>{{ detectionResult.reason }}</span>
        </div>
        <div v-else class="result-danger">
          <el-icon class="danger-icon"><AlertTriangle /></el-icon>
          <span>检测到违规内容！</span>
          <div class="violations-list">
            <h4>违规详情：</h4>
            <div v-for="(v, index) in detectionResult.violations" :key="index" class="violation-item">
              <div class="violation-time">{{ v.time }}</div>
              <div class="violation-sender">{{ v.sender }}</div>
              <div class="violation-content">{{ v.content }}</div>
              <div class="violation-meta">
                <span :class="'risk-' + v.risk_level.toLowerCase()">{{ v.risk_level }}风险</span>
                <span class="violation-type">{{ v.type }}</span>
              </div>
            </div>
            <div class="summary">{{ detectionResult.summary }}</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>import { ref } from 'vue';
import { CheckCircle, AlertTriangle } from '@element-plus/icons-vue';
import axios from 'axios';
const startTime = ref('');
const endTime = ref('');
const messages = ref([]);
const loading = ref(false);
const detecting = ref(false);
const detectionResult = ref(null);
const detectedViolations = ref({});
const loadMessages = async () => {
 if (!startTime.value || !endTime.value) {
 alert('请选择时间范围');
 return;
 }
 loading.value = true;
 try {
 const response = await axios.post('/api/safety/get_messages', {
 start_time: startTime.value,
 end_time: endTime.value
 });
 if (response.code === 0) {
 messages.value = response.data.messages;
 detectedViolations.value = {};
 detectionResult.value = null;
 }
 }
 catch (error) {
 console.error('查询消息失败:', error);
 alert('查询失败');
 }
 finally {
 loading.value = false;
 }
};
const startDetection = async () => {
 if (!messages.value.length)
 return;
 detecting.value = true;
 detectionResult.value = null;
 detectedViolations.value = {};
 try {
 const response = await axios.post('/api/safety/detect', {
 messages: messages.value
 });
 if (response.code === 0) {
 detectionResult.value = response.data;
 // 标记违规消息
 if (!detectionResult.value.safe && detectionResult.value.violations) {
 const violationMap = {};
 detectionResult.value.violations.forEach((v, idx) => {
 // 找到对应的消息索引
 const msgIndex = messages.value.findIndex(m => m.created_at === v.time &&
 m.sender_name === v.sender &&
 m.content.includes(v.content));
 if (msgIndex !== -1) {
 violationMap[msgIndex] = v;
 }
 });
 detectedViolations.value = violationMap;
 }
 }
 }
 catch (error) {
 console.error('检测失败:', error);
 alert('检测失败');
 }
 finally {
 detecting.value = false;
 }
};
</script>

<style scoped>
.safety-container {
  padding: 20px;
  background: #f5f5f5;
  min-height: 100vh;
}

.header {
  margin-bottom: 20px;
}

.header h2 {
  margin: 0;
  color: #333;
}

.query-section {
  display: flex;
  gap: 15px;
  align-items: center;
  margin-bottom: 20px;
  padding: 15px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.time-range {
  display: flex;
  align-items: center;
  gap: 10px;
}

.separator {
  color: #999;
}

.messages-section {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  border-bottom: 1px solid #eee;
}

.section-header span {
  font-weight: bold;
}

.count {
  color: #666;
  font-weight: normal;
}

.messages-list {
  max-height: 400px;
  overflow-y: auto;
}

.message-item {
  padding: 12px 15px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  align-items: flex-start;
  gap: 12px;
  position: relative;
}

.message-item:hover {
  background: #fafafa;
}

.message-item.violation {
  background: #fff5f5;
}

.message-time {
  font-size: 12px;
  color: #999;
  white-space: nowrap;
}

.message-sender {
  font-weight: bold;
  min-width: 100px;
}

.message-sender.user {
  color: #409eff;
}

.message-sender.de {
  color: #67c23a;
}

.message-content {
  flex: 1;
  word-break: break-all;
  color: #333;
}

.violation-tag {
  background: #f56c6c;
  color: white;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.result-section {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.result-content {
  padding: 20px;
}

.result-safe {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #67c23a;
  font-size: 18px;
}

.success-icon {
  font-size: 24px;
}

.result-danger {
  color: #f56c6c;
}

.danger-icon {
  font-size: 24px;
  margin-bottom: 15px;
}

.violations-list {
  margin-top: 15px;
  padding: 15px;
  background: #fff5f5;
  border-radius: 8px;
}

.violation-item {
  padding: 10px;
  border-bottom: 1px solid #ffeef0;
}

.violation-item:last-child {
  border-bottom: none;
}

.violation-time {
  font-size: 12px;
  color: #999;
}

.violation-sender {
  font-weight: bold;
  margin: 5px 0;
}

.violation-content {
  color: #333;
  margin: 5px 0;
}

.violation-meta {
  display: flex;
  gap: 10px;
}

.risk-high {
  background: #f56c6c;
  color: white;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}

.risk-medium {
  background: #e6a23c;
  color: white;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}

.risk-low {
  background: #909399;
  color: white;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}

.violation-type {
  background: #f0f0f0;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}

.summary {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px dashed #ffeef0;
  font-weight: bold;
}
</style>