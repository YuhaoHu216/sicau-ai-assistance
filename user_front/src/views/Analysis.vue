<template>
  <div class="ai-query-wrapper">
    <!-- 主内容区域 -->
    <div class="main-panel">
      <div class="panel-header">
        <h2>📊 智能数据查询</h2>
        <p>用自然语言查询数据库，智能生成可视化图表</p>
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
        <!-- 图表预览区域 -->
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

        <!-- 空状态 -->
        <div v-else class="empty-panel">
          <div class="empty-icon">🤖</div>
          <h3>开始智能数据查询</h3>
          <p>在下方输入框中输入您的数据问题，我将自动为您查询并生成可视化图表</p>
          <div class="example-list">
            <span class="example-title">💡 试试这些问题：</span>
            <ul>
              <li>最近7天的销售额趋势</li>
              <li>按地区统计订单量</li>
              <li>哪些产品销量最高</li>
              <li>客户年龄分布情况</li>
            </ul>
          </div>
        </div>
      </div>
    </div>

    <!-- 右侧固定聊天窗口 -->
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
            <el-button size="mini" @click="viewResult(index)">查看结果</el-button>
            <el-button size="mini" @click="retryQuery(index)">重试</el-button>
          </div>
        </div>

        <div v-if="loading" class="loading-message">
          <div class="loading-dots">
            <span></span><span></span><span></span>
          </div>
          <span>正在分析...</span>
        </div>
      </div>

      <!-- 底部输入框 -->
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
</template>

<script setup>
import { ref, onMounted, nextTick, computed } from 'vue'
import { analysisApi } from '../api'
import * as echarts from 'echarts'

const inputText = ref('')
const loading = ref(false)
const chatHistory = ref([])
const currentResult = ref(null)
const activeTab = ref('chart')
const chartDisplayRef = ref(null)
const chatMessagesRef = ref(null)

const quickActions = [
  { label: '📈 近7天销售额', query: '近7天的销售额趋势' },
  { label: '📊 订单量统计', query: '按地区统计订单量' },
  { label: '🏆 产品销量排行', query: '销量最高的产品' },
  { label: '👥 客户分布', query: '客户地区分布' }
]

const suggestions = computed(() => {
  if (chatHistory.value.length === 0) {
    return ['最近30天销售额', '按产品分类统计']
  }
  const lastMsg = chatHistory.value[chatHistory.value.length - 1]
  if (lastMsg && !lastMsg.isUser) {
    return ['换个维度查看', '查看更详细数据', '同比分析']
  }
  return ['继续追问', '修改时间范围', '其他维度']
})

const chartInstance = ref(null)

const formatColumnLabel = (col) => {
  const labelMap = {
    total_sales: '销售额',
    order_count: '订单数',
    customer_count: '客户数',
    product_count: '产品数',
    total_stock: '库存总量',
    date: '日期',
    month: '月份',
    region: '地区',
    category: '分类',
    product_name: '产品名称',
    customer_name: '客户名称',
    gender: '性别',
    age_group: '年龄段',
    sales_person: '业务员',
    status: '状态'
  }
  return labelMap[col] || col
}

const scrollToBottom = () => {
  nextTick(() => {
    if (chatMessagesRef.value) {
      chatMessagesRef.value.scrollTop = chatMessagesRef.value.scrollHeight
    }
  })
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
    isUser: true,
    text: question,
    result: null
  })

  scrollToBottom()
  loading.value = true

  try {
    const response = await analysisApi.ask({ question })

    if (response.code === 0) {
      const result = response.data

      if (result.error) {
        chatHistory.value.push({
          isUser: false,
          text: result.error,
          result: null
        })
      } else {
        const aiResponse = {
          isUser: false,
          text: result.text,
          result: {
            sql: result.sql,
            chartType: result.chartType,
            chartData: result.chartData,
            columns: result.columns,
            data: result.data
          }
        }
        chatHistory.value.push(aiResponse)

        currentResult.value = {
          title: result.chartData?.title || '数据查询结果',
          ...aiResponse.result
        }

        nextTick(() => {
          renderChart(result.chartType, result.chartData)
        })
      }
    } else {
      chatHistory.value.push({
        isUser: false,
        text: '查询失败：' + (response.msg || '未知错误'),
        result: null
      })
    }
  } catch (error) {
    console.error('查询失败:', error)
    chatHistory.value.push({
      isUser: false,
      text: '网络错误，请稍后重试',
      result: null
    })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

const viewResult = (index) => {
  const msg = chatHistory.value[index]
  if (msg && msg.result) {
    currentResult.value = {
      title: msg.result.chartData?.title || '数据查询结果',
      ...msg.result
    }
    activeTab.value = 'chart'
    nextTick(() => {
      renderChart(msg.result.chartType, msg.result.chartData)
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
  if (chartInstance.value) {
    chartInstance.value.dispose()
    chartInstance.value = null
  }
}

const renderChart = (chartType, chartData) => {
  if (!chartType || !chartData || !chartDisplayRef.value) return

  if (chartInstance.value) {
    chartInstance.value.dispose()
  }

  chartInstance.value = echarts.init(chartDisplayRef.value)

  const colors = ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc']

  let option = {}

  if (chartType === 'line') {
    option = {
      backgroundColor: 'rgba(10, 22, 40, 0.8)',
      tooltip: {
        trigger: 'axis',
        backgroundColor: 'rgba(0, 20, 50, 0.9)',
        borderColor: '#00f0ff',
        textStyle: { color: '#fff' }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        top: '15%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: chartData.xAxis,
        axisLine: { lineStyle: { color: 'rgba(0, 240, 255, 0.5)' } },
        axisLabel: { color: '#fff', fontSize: 12 }
      },
      yAxis: {
        type: 'value',
        axisLine: { show: false },
        axisLabel: { color: 'rgba(255, 255, 255, 0.7)', fontSize: 12 },
        splitLine: { lineStyle: { color: 'rgba(0, 240, 255, 0.1)' } }
      },
      series: chartData.series.map((s, i) => ({
        name: s.name,
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 10,
        lineStyle: {
          color: colors[i % colors.length],
          width: 3
        },
        itemStyle: {
          color: colors[i % colors.length],
          borderWidth: 2,
          borderColor: '#fff'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors[i % colors.length] + '70' },
            { offset: 1, color: colors[i % colors.length] + '10' }
          ])
        },
        data: s.data,
        animationDuration: 2000,
        animationEasing: 'cubicOut'
      }))
    }
  } else if (chartType === 'bar') {
    option = {
      backgroundColor: 'rgba(10, 22, 40, 0.8)',
      tooltip: {
        trigger: 'axis',
        backgroundColor: 'rgba(0, 20, 50, 0.9)',
        borderColor: '#00f0ff',
        textStyle: { color: '#fff' }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        top: '15%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: chartData.xAxis,
        axisLine: { lineStyle: { color: 'rgba(0, 240, 255, 0.5)' } },
        axisLabel: { color: '#fff', fontSize: 11, rotate: 30 }
      },
      yAxis: {
        type: 'value',
        axisLine: { show: false },
        axisLabel: { color: 'rgba(255, 255, 255, 0.7)', fontSize: 12 },
        splitLine: { lineStyle: { color: 'rgba(0, 240, 255, 0.1)' } }
      },
      series: chartData.series.map((s, i) => ({
        name: s.name,
        type: 'bar',
        barWidth: '50%',
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: colors[i % colors.length] },
            { offset: 1, color: colors[i % colors.length] + '80' }
          ]),
          borderRadius: [8, 8, 0, 0]
        },
        emphasis: {
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#33f0ff' },
              { offset: 1, color: '#22aaff' }
            ])
          }
        },
        data: s.data,
        animationDuration: 1500,
        animationEasing: 'elasticOut',
        animationDelay: function(idx) {
          return idx * 100
        }
      }))
    }
  } else if (chartType === 'pie') {
    option = {
      backgroundColor: 'rgba(10, 22, 40, 0.8)',
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(0, 20, 50, 0.9)',
        borderColor: '#00f0ff',
        textStyle: { color: '#fff' },
        formatter: '{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        right: '5%',
        top: 'center',
        textStyle: { color: '#fff' }
      },
      series: [{
        type: 'pie',
        radius: ['35%', '70%'],
        center: ['45%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#1a2a4a',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 20,
            fontWeight: 'bold',
            color: '#fff'
          },
          itemStyle: {
            shadowBlur: 20,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        },
        labelLine: { show: false },
        data: chartData.data.map((d, i) => ({
          name: d.name,
          value: d.value,
          itemStyle: { color: colors[i % colors.length] }
        })),
        animationType: 'scale',
        animationEasing: 'elasticOut',
        animationDuration: 1500
      }]
    }
  }

  if (option) {
    chartInstance.value.setOption(option)
  }
}

const handleResize = () => {
  if (chartInstance.value) {
    chartInstance.value.resize()
  }
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
})
</script>

<style scoped>
.ai-query-wrapper {
  display: flex;
  min-height: 100vh;
  background: linear-gradient(135deg, #0a1628 0%, #1a2a4a 50%, #0a1628 100%);
  font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
}

.main-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 20px;
  border-right: 1px solid rgba(0, 240, 255, 0.2);
}

.panel-header {
  text-align: center;
  padding-bottom: 20px;
  border-bottom: 1px solid rgba(0, 240, 255, 0.2);
}

.panel-header h2 {
  margin: 0 0 10px 0;
  font-size: 28px;
  background: linear-gradient(90deg, #00f0ff, #00ff88);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.panel-header p {
  margin: 0;
  color: rgba(255, 255, 255, 0.6);
  font-size: 14px;
}

.quick-actions {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px 0;
  flex-wrap: wrap;
}

.action-label {
  color: rgba(255, 255, 255, 0.7);
  font-size: 14px;
}

.quick-actions .el-button {
  background: rgba(0, 240, 255, 0.1);
  border-color: rgba(0, 240, 255, 0.3);
  color: #fff;
}

.quick-actions .el-button:hover {
  background: rgba(0, 240, 255, 0.3);
}

.content-area {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}

.result-panel {
  width: 100%;
  height: 100%;
  background: rgba(0, 20, 50, 0.6);
  border: 1px solid rgba(0, 240, 255, 0.2);
  border-radius: 15px;
  overflow: hidden;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: rgba(0, 240, 255, 0.1);
  border-bottom: 1px solid rgba(0, 240, 255, 0.2);
}

.result-header h3 {
  margin: 0;
  color: #00f0ff;
  font-size: 16px;
}

.view-tabs {
  display: flex;
  gap: 5px;
}

.view-tabs .el-button {
  padding: 5px 12px;
  font-size: 12px;
}

.result-content {
  height: calc(100% - 60px);
  padding: 15px;
  overflow: auto;
}

.chart-display {
  width: 100%;
  height: 100%;
}

.chart-area {
  width: 100%;
  height: 100%;
  min-height: 400px;
}

.table-display {
  max-height: calc(100% - 20px);
  overflow: auto;
}

.table-display :deep(.el-table) {
  background: transparent;
}

.table-display :deep(.el-table__header th) {
  background: rgba(0, 240, 255, 0.1);
  color: #00f0ff;
  border-color: rgba(0, 240, 255, 0.2);
}

.table-display :deep(.el-table__body tr) {
  color: rgba(255, 255, 255, 0.8);
  border-color: rgba(0, 240, 255, 0.1);
}

.table-display :deep(.el-table__body tr:hover) {
  background: rgba(0, 240, 255, 0.1);
}

.sql-display {
  background: rgba(0, 0, 0, 0.5);
  border-radius: 10px;
  padding: 15px;
  overflow: auto;
  max-height: calc(100% - 20px);
}

.sql-display pre {
  margin: 0;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 13px;
  color: #00f0ff;
  white-space: pre-wrap;
  word-break: break-all;
}

.empty-panel {
  text-align: center;
  color: rgba(255, 255, 255, 0.7);
}

.empty-icon {
  font-size: 80px;
  margin-bottom: 20px;
}

.empty-panel h3 {
  margin: 0 0 15px 0;
  font-size: 22px;
  color: #00f0ff;
}

.empty-panel p {
  margin: 0 0 30px 0;
  font-size: 14px;
}

.example-list {
  background: rgba(0, 20, 50, 0.6);
  border-radius: 12px;
  padding: 20px;
  text-align: left;
  max-width: 400px;
  margin: 0 auto;
}

.example-title {
  color: #00f0ff;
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
  color: #00f0ff;
}

.chat-panel {
  width: 420px;
  display: flex;
  flex-direction: column;
  background: rgba(10, 22, 40, 0.95);
  border-left: 1px solid rgba(0, 240, 255, 0.2);
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: rgba(0, 240, 255, 0.1);
  border-bottom: 1px solid rgba(0, 240, 255, 0.2);
}

.chat-title {
  color: #00f0ff;
  font-size: 16px;
  font-weight: 500;
}

.clear-btn {
  color: rgba(255, 255, 255, 0.6);
  border: none;
  padding: 4px 12px;
}

.clear-btn:hover {
  color: #ff6b6b;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 15px;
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
  background: rgba(0, 240, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  flex-shrink: 0;
}

.user .message-avatar {
  background: rgba(0, 255, 136, 0.2);
}

.message-content {
  max-width: 75%;
  background: rgba(0, 20, 50, 0.8);
  border: 1px solid rgba(0, 240, 255, 0.2);
  border-radius: 12px;
  padding: 10px 14px;
}

.user .message-content {
  background: rgba(0, 100, 200, 0.4);
  border-color: rgba(0, 150, 255, 0.3);
}

.message-text {
  margin: 0;
  color: #fff;
  font-size: 14px;
  line-height: 1.5;
}

.message-preview {
  margin-top: 8px;
}

.preview-tag {
  display: inline-block;
  padding: 2px 8px;
  background: rgba(0, 240, 255, 0.2);
  border-radius: 10px;
  font-size: 11px;
  color: #00f0ff;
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
  background: rgba(0, 20, 50, 0.8);
  border-radius: 12px;
}

.loading-dots {
  display: flex;
  gap: 4px;
}

.loading-dots span {
  width: 6px;
  height: 6px;
  background: #00f0ff;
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
  background: rgba(10, 22, 40, 0.9);
  border-top: 1px solid rgba(0, 240, 255, 0.2);
}

.input-row {
  display: flex;
  gap: 10px;
}

.query-input {
  flex: 1;
}

.query-input :deep(.el-input__wrapper) {
  background: rgba(0, 20, 50, 0.8);
  border: 1px solid rgba(0, 240, 255, 0.3);
  border-radius: 20px;
}

.query-input :deep(.el-input__inner) {
  color: #fff;
}

.input-row .el-button {
  border-radius: 20px;
  padding: 0 20px;
  background: linear-gradient(135deg, #00f0ff, #0099ff);
  border: none;
}

.suggestions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.suggest-label {
  color: rgba(255, 255, 255, 0.5);
  font-size: 12px;
}

.suggest-tag {
  padding: 4px 10px;
  background: rgba(0, 240, 255, 0.1);
  border: 1px solid rgba(0, 240, 255, 0.2);
  border-radius: 15px;
  color: rgba(255, 255, 255, 0.7);
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.suggest-tag:hover {
  background: rgba(0, 240, 255, 0.3);
  color: #fff;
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

@media (max-width: 900px) {
  .chat-panel {
    width: 350px;
  }

  .main-panel {
    padding: 10px;
  }
}

@media (max-width: 768px) {
  .ai-query-wrapper {
    flex-direction: column;
  }

  .chat-panel {
    width: 100%;
    height: 50vh;
    border-left: none;
    border-top: 1px solid rgba(0, 240, 255, 0.2);
  }

  .main-panel {
    border-right: none;
    border-bottom: 1px solid rgba(0, 240, 255, 0.2);
    flex: 1;
  }

  .chart-area {
    min-height: 250px;
  }
}
</style>