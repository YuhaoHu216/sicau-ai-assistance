<template>
  <div class="analysis-container">
    <div class="header">
      <h2>📊 AI智能问数</h2>
      <p>用自然语言查询用户数据，智能生成可视化图表</p>
    </div>

    <div class="quick-actions">
      <span class="action-label">快捷查询：</span>
      <el-button
        v-for="action in quickActions"
        :key="action.label"
        size="small"
        @click="handleQuickAction(action.query)"
      >
        {{ action.label }}
      </el-button>
    </div>

    <div class="content-area">
      <div class="main-panel">
        <div v-if="currentResult" class="result-panel">
          <div class="result-header">
            <h3>{{ currentResult.title }}</h3>
            <div class="view-tabs">
              <el-button
                :type="activeTab === 'chart' ? 'primary' : 'default'"
                size="small"
                @click="activeTab = 'chart'"
              >
                📈 图表
              </el-button>
              <el-button
                :type="activeTab === 'table' ? 'primary' : 'default'"
                size="small"
                @click="activeTab = 'table'"
              >
                📋 表格
              </el-button>
              <el-button
                :type="activeTab === 'sql' ? 'primary' : 'default'"
                size="small"
                @click="activeTab = 'sql'"
              >
                📝 SQL
              </el-button>
            </div>
          </div>

          <div class="result-content">
            <div v-if="activeTab === 'chart'" class="chart-display">
              <div ref="chartDisplayRef" class="chart-area"></div>
            </div>
            <div v-else-if="activeTab === 'table'" class="table-display">
              <el-table
                :data="currentResult.data"
                stripe
                border
                style="width: 100%"
              >
                <el-table-column
                  v-for="col in currentResult.columns"
                  :key="col"
                  :prop="col"
                  :label="formatColumnLabel(col)"
                  sortable
                />
              </el-table>
            </div>
            <div v-else-if="activeTab === 'sql'" class="sql-display">
              <pre>{{ currentResult.sql }}</pre>
            </div>
          </div>
        </div>

        <div v-else class="empty-panel">
          <div class="empty-icon">🤖</div>
          <h3>开始智能数据查询</h3>
          <p>在下方输入框中输入您的数据问题，我将自动为您查询并生成可视化图表</p>
          <div class="example-list">
            <span class="example-title">💡 试试这些问题：</span>
            <ul>
              <li>当前系统一共有多少用户？</li>
              <li>最近7天新增用户趋势</li>
              <li>用户角色分布情况</li>
              <li>今日新增多少用户？</li>
            </ul>
          </div>
        </div>
      </div>

      <div class="chat-panel">
        <div class="chat-header">
          <span class="chat-title">💬 对话历史</span>
          <el-button size="small" @click="clearHistory" class="clear-btn">
            清空
          </el-button>
        </div>

        <div class="chat-messages" ref="chatMessagesRef">
          <div
            v-for="(msg, index) in chatHistory"
            :key="index"
            class="chat-message"
            :class="{ user: msg.isUser }"
          >
            <div class="message-avatar">
              {{ msg.isUser ? '👤' : '🤖' }}
            </div>
            <div class="message-content">
              <p class="message-text">{{ msg.text }}</p>
              <div v-if="msg.result && msg.result.chartType" class="message-preview">
                <span class="preview-tag">{{ msg.result.chartType }}</span>
              </div>
            </div>
            <div v-if="!msg.isUser" class="message-actions">
              <el-button size="small" @click="viewResult(index)">查看结果</el-button>
              <el-button size="small" @click="retryQuery(index)">重试</el-button>
            </div>
          </div>

          <div v-if="loading" class="loading-message">
            <div class="loading-dots">
              <span></span><span></span><span></span>
            </div>
            <span>正在分析...</span>
          </div>
        </div>

        <div class="chat-input-wrapper">
          <div class="input-row">
            <el-input
              v-model="inputText"
              placeholder="输入您的数据问题..."
              @keyup.enter="sendQuery"
              class="query-input"
            />
            <el-button type="primary" @click="sendQuery" :loading="loading">
              发送
            </el-button>
          </div>
          <div class="suggestions">
            <span class="suggest-label">💡 追问建议：</span>
            <span
              v-for="suggestion in suggestions"
              :key="suggestion"
              class="suggest-tag"
              @click="inputText = suggestion"
            >
              {{ suggestion }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import { analysisApi } from '../api'

const quickActions = [
  { label: '👥 用户总数', query: '当前系统一共有多少用户？' },
  { label: '📈 近7天趋势', query: '最近7天新增用户趋势' },
  { label: '🔢 今日新增', query: '今日新增多少用户？' },
  { label: '👤 角色分布', query: '用户角色分布情况' }
]

const suggestions = ['查看所有用户', '最近注册的用户', '管理员有哪些']
const inputText = ref('')
const loading = ref(false)
const chatHistory = ref([])
const currentResult = ref(null)
const chartDisplayRef = ref(null)
const chatMessagesRef = ref(null)
const activeTab = ref('chart')
let chartInstance = null

const formatColumnLabel = (col) => {
  const labels = {
    'uid': '用户ID',
    'phone': '手机号',
    'nickname': '昵称',
    'role': '角色',
    'avatar': '头像',
    'created_at': '创建时间',
    'updated_at': '更新时间',
    'user_count': '用户数量',
    'date': '日期',
    'new_users': '新增用户',
    'today_new_users': '今日新增'
  }
  return labels[col] || col
}

const handleQuickAction = (query) => {
  inputText.value = query
  sendQuery()
}

const sendQuery = async () => {
  if (!inputText.value.trim() || loading.value) return

  const question = inputText.value.trim()
  inputText.value = ''

  chatHistory.value.push({
    text: question,
    isUser: true,
    result: null
  })

  loading.value = true

  try {
    console.log('发送查询请求:', { question })
    const response = await analysisApi.ask({ question })
    console.log('收到响应:', response)

    if (response.code === 0) {
      const result = response.data
      chatHistory.value.push({
        text: result.text || result.chartType || '查询完成',
        isUser: false,
        result: result
      })
      const chartOption = buildChartOption(result.chartType, result.chartData)
      currentResult.value = {
        title: question,
        data: result.data || [],
        columns: result.columns || [],
        sql: result.sql || '',
        chartType: result.chartType,
        chartOption: chartOption
      }
      activeTab.value = 'chart'
      nextTick(() => {
        renderChart(chartOption)
      })
    } else {
      console.log('业务错误:', response)
      chatHistory.value.push({
        text: response.message || '查询失败',
        isUser: false,
        result: null
      })
    }
  } catch (error) {
    console.error('查询失败:', error)
    const errorMsg = error.response?.data?.message || error.message || '查询失败，请重试'
    chatHistory.value.push({
      text: errorMsg,
      isUser: false,
      result: null
    })
  } finally {
    loading.value = false
    nextTick(() => {
      if (chatMessagesRef.value) {
        chatMessagesRef.value.scrollTop = chatMessagesRef.value.scrollHeight
      }
    })
  }
}

const renderChart = (option) => {
  if (!chartDisplayRef.value) return

  if (chartInstance) {
    chartInstance.dispose()
  }

  chartInstance = echarts.init(chartDisplayRef.value)
  chartInstance.setOption(option)

  window.addEventListener('resize', () => {
    chartInstance?.resize()
  })
}

const buildChartOption = (chartType, chartData) => {
  if (!chartType || !chartData) return null

  const options = {
    title: {
      text: chartData.title || '数据统计',
      left: 'center',
      textStyle: {
        color: '#333'
      }
    },
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: chartData.series ? chartData.series.map(s => s.name) : [],
      bottom: 10
    }
  }

  if (chartType === 'line') {
    return {
      ...options,
      xAxis: {
        type: 'category',
        data: chartData.xAxis || [],
        axisLabel: {
          color: '#666'
        }
      },
      yAxis: {
        type: 'value',
        axisLabel: {
          color: '#666'
        }
      },
      series: chartData.series ? chartData.series.map(s => ({
        ...s,
        type: 'line',
        smooth: true,
        areaStyle: {
          opacity: 0.3
        }
      })) : []
    }
  } else if (chartType === 'bar') {
    return {
      ...options,
      xAxis: {
        type: 'category',
        data: chartData.xAxis || [],
        axisLabel: {
          color: '#666'
        }
      },
      yAxis: {
        type: 'value',
        axisLabel: {
          color: '#666'
        }
      },
      series: chartData.series ? chartData.series.map(s => ({
        ...s,
        type: 'bar'
      })) : []
    }
  } else if (chartType === 'pie') {
    return {
      ...options,
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)'
      },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['50%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: true,
          color: '#333'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold'
          }
        },
        data: chartData.data || []
      }]
    }
  }

  return null
}

const viewResult = (index) => {
  const msg = chatHistory.value[index]
  if (msg && msg.result) {
    const chartOption = buildChartOption(msg.result.chartType, msg.result.chartData)
    currentResult.value = {
      title: chatHistory.value[index - 1]?.text || '查询结果',
      data: msg.result.data || [],
      columns: msg.result.columns || [],
      sql: msg.result.sql || '',
      chartType: msg.result.chartType,
      chartOption: chartOption
    }
    activeTab.value = 'chart'
    nextTick(() => {
      renderChart(chartOption)
    })
  }
}

const retryQuery = (index) => {
  const prevMsg = chatHistory.value[index - 1]
  if (prevMsg && prevMsg.isUser) {
    inputText.value = prevMsg.text
    sendQuery()
  }
}

const clearHistory = () => {
  chatHistory.value = []
  currentResult.value = null
}
</script>

<style scoped>
.analysis-container {
  padding: 20px;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
}

.header {
  margin-bottom: 20px;
}

.header h2 {
  margin: 0 0 10px 0;
  font-size: 24px;
}

.header p {
  margin: 0;
  color: #666;
}

.quick-actions {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.action-label {
  color: #666;
  font-size: 14px;
}

.quick-actions .el-button {
  background: rgba(64, 158, 255, 0.1);
  border-color: rgba(64, 158, 255, 0.3);
  color: #409eff;
}

.quick-actions .el-button:hover {
  background: rgba(64, 158, 255, 0.2);
}

.content-area {
  flex: 1;
  display: flex;
  gap: 20px;
  min-height: 0;
}

.main-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.result-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: #f5f7fa;
  border-bottom: 1px solid #eee;
}

.result-header h3 {
  margin: 0;
  color: #333;
  font-size: 16px;
}

.view-tabs {
  display: flex;
  gap: 5px;
}

.result-content {
  flex: 1;
  padding: 15px;
  overflow: auto;
  min-height: 0;
}

.chart-display {
  width: 100%;
  height: 100%;
  min-height: 400px;
}

.chart-area {
  width: 100%;
  height: 100%;
  min-height: 400px;
}

.table-display {
  height: 100%;
  overflow: auto;
}

.table-display :deep(.el-table) {
  background: transparent;
}

.sql-display {
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  padding: 15px;
  overflow: auto;
  height: 100%;
}

.sql-display pre {
  margin: 0;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 13px;
  color: #1e293b;
  white-space: pre-wrap;
  word-break: break-all;
}

.empty-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: #666;
  background: #fff;
  border-radius: 12px;
  padding: 40px;
}

.empty-icon {
  font-size: 80px;
  margin-bottom: 20px;
}

.empty-panel h3 {
  margin: 0 0 15px 0;
  font-size: 22px;
  color: #409eff;
}

.empty-panel p {
  margin: 0 0 30px 0;
  font-size: 14px;
  max-width: 500px;
}

.example-list {
  background: #f5f7fa;
  border-radius: 12px;
  padding: 20px;
  text-align: left;
  max-width: 400px;
}

.example-title {
  color: #409eff;
  font-size: 14px;
  font-weight: 500;
}

.example-list ul {
  list-style: none;
  padding: 0;
  margin: 15px 0 0 0;
}

.example-list li {
  padding: 8px 0 8px 20px;
  position: relative;
  font-size: 14px;
}

.example-list li::before {
  content: '▸';
  position: absolute;
  left: 0;
  color: #409eff;
}

.chat-panel {
  width: 380px;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: #f5f7fa;
  border-bottom: 1px solid #eee;
}

.chat-title {
  color: #333;
  font-size: 16px;
  font-weight: 500;
}

.clear-btn {
  color: #999;
  border: none;
  padding: 4px 12px;
}

.clear-btn:hover {
  color: #f56c6c;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 15px;
  min-height: 0;
}

.chat-message {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
  animation: fadeIn 0.3s ease-out;
}

.chat-message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: rgba(64, 158, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  flex-shrink: 0;
}

.user .message-avatar {
  background: rgba(64, 158, 255, 0.2);
}

.message-content {
  max-width: 75%;
  background: #f5f7fa;
  border-radius: 12px;
  padding: 10px 14px;
}

.user .message-content {
  background: rgba(64, 158, 255, 0.1);
}

.message-text {
  margin: 0;
  color: #1e293b;
  font-size: 14px;
  line-height: 1.5;
}

.message-preview {
  margin-top: 8px;
}

.preview-tag {
  display: inline-block;
  padding: 2px 8px;
  background: rgba(64, 158, 255, 0.1);
  border-radius: 10px;
  font-size: 11px;
  color: #409eff;
}

.message-actions {
  display: flex;
  flex-direction: column;
  gap: 5px;
  flex-shrink: 0;
}

.message-actions .el-button {
  padding: 4px 8px;
  font-size: 11px;
}

.loading-message {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 15px;
  background: #f5f7fa;
  border-radius: 12px;
}

.loading-dots {
  display: flex;
  gap: 4px;
}

.loading-dots span {
  width: 6px;
  height: 6px;
  background: #409eff;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out both;
}

.loading-dots span:nth-child(1) {
  animation-delay: -0.32s;
}

.loading-dots span:nth-child(2) {
  animation-delay: -0.16s;
}

.chat-input-wrapper {
  padding: 15px;
  background: #f5f7fa;
  border-top: 1px solid #eee;
}

.input-row {
  display: flex;
  gap: 10px;
}

.query-input {
  flex: 1;
}

.query-input :deep(.el-input__wrapper) {
  background: #fff;
  border: 1px solid #dcdfe6;
  border-radius: 20px;
}

.query-input :deep(.el-input__inner) {
  color: #333;
}

.input-row .el-button {
  border-radius: 20px;
  padding: 0 20px;
}

.suggestions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.suggest-label {
  color: #999;
  font-size: 12px;
}

.suggest-tag {
  padding: 4px 10px;
  background: rgba(64, 158, 255, 0.05);
  border: 1px solid rgba(64, 158, 255, 0.2);
  border-radius: 15px;
  color: #666;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.suggest-tag:hover {
  background: rgba(64, 158, 255, 0.1);
  color: #409eff;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes bounce {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}
</style>
