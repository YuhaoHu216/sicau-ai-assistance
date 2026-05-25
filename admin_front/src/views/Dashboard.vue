<template>
  <div class="dashboard-container">
    <h2>数据概览</h2>
    
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon users-icon"></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.userCount }}</div>
          <div class="stat-label">用户总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon message-icon"></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.messageCount }}</div>
          <div class="stat-label">消息总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon model-icon"></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.modelCallCount }}</div>
          <div class="stat-label">模型调用</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon function-icon"></div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.functionCallCount }}</div>
          <div class="stat-label">Function调用</div>
        </div>
      </div>
    </div>

    <div class="chart-section">
      <h3>近24小时消息趋势</h3>
      <div ref="chartRef" class="chart"></div>
    </div>

    <div class="chart-section">
      <h3>用户角色分布</h3>
      <div ref="pieChartRef" class="chart"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const stats = reactive({
  userCount: 1256,
  messageCount: 8934,
  modelCallCount: 3421,
  functionCallCount: 1876
})

const chartRef = ref(null)
const pieChartRef = ref(null)
let chart = null
let pieChart = null

const initCharts = () => {
  if (chartRef.value) {
    chart = echarts.init(chartRef.value)
    chart.setOption({
      title: { text: '消息趋势' },
      xAxis: { type: 'category', data: ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00'] },
      yAxis: { type: 'value' },
      series: [{ data: [120, 80, 450, 680, 520, 720], type: 'line' }]
    })
  }

  if (pieChartRef.value) {
    pieChart = echarts.init(pieChartRef.value)
    pieChart.setOption({
      title: { text: '角色分布' },
      series: [{
        type: 'pie',
        data: [
          { value: 56, name: '管理员' },
          { value: 1200, name: '普通用户' }
        ]
      }]
    })
  }
}

const handleResize = () => {
  chart?.resize()
  pieChart?.resize()
}

onMounted(() => {
  initCharts()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  chart?.dispose()
  pieChart?.dispose()
})
</script>

<style scoped>
.dashboard-container {
  padding: 20px;
}

.dashboard-container h2 {
  margin-bottom: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: center;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
}

.users-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.message-icon {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.model-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.function-icon {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
}

.chart-section {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-bottom: 20px;
}

.chart-section h3 {
  margin-bottom: 15px;
}

.chart {
  height: 300px;
}
</style>