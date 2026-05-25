<template>
  <div class="data-screen">
    <div class="screen-header">
      <h1>智能对话系统数据可视化大屏</h1>
      <div class="header-time">{{ currentTime }}</div>
    </div>

    <div class="screen-content">
      <div class="content-left">
        <div class="chart-card">
          <h3>用户增长趋势</h3>
          <div ref="lineChartRef" class="chart-container"></div>
        </div>
        <div class="chart-card">
          <h3>消息类型分布</h3>
          <div ref="pieChartRef" class="chart-container"></div>
        </div>
      </div>

      <div class="content-center">
        <div class="chart-card globe-card">
          <h3>用户地域分布</h3>
          <div ref="globeChartRef" class="chart-container globe-container"></div>
        </div>
      </div>

      <div class="content-right">
        <div class="chart-card bar-card">
          <h3>功能使用对比</h3>
          <div ref="barChartRef" class="chart-container"></div>
        </div>
        <div class="chart-card">
          <h3>热门关键词</h3>
          <div ref="wordCloudRef" class="chart-container wordcloud-container"></div>
        </div>
      </div>
    </div>

    <div class="screen-footer">
      <div class="stat-item">
        <span class="stat-label">总用户数</span>
        <span class="stat-value">{{ mockData.totalUsers }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">今日消息</span>
        <span class="stat-value">{{ mockData.todayMessages }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">在线人数</span>
        <span class="stat-value">{{ mockData.onlineUsers }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">活跃群组</span>
        <span class="stat-value">{{ mockData.activeGroups }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, reactive } from 'vue'
import * as echarts from 'echarts'
import 'echarts-gl'
import * as THREE from 'three'

const lineChartRef = ref(null)
const pieChartRef = ref(null)
const globeChartRef = ref(null)
const barChartRef = ref(null)
const wordCloudRef = ref(null)

let lineChart = null
let pieChart = null
let globeChart = null
let barChart = null
let threeJsGlobe = null
let animationId = null

const currentTime = ref('')

const mockData = reactive({
  totalUsers: 12859,
  todayMessages: 35678,
  onlineUsers: 2341,
  activeGroups: 156
})

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

const initLineChart = () => {
  if (!lineChartRef.value) return

  lineChart = echarts.init(lineChartRef.value)

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(0, 20, 50, 0.8)',
      borderColor: '#00f0ff',
      textStyle: { color: '#fff' }
    },
    grid: {
      left: '5%',
      right: '5%',
      bottom: '10%',
      top: '15%'
    },
    xAxis: {
      type: 'category',
      data: ['1月', '2月', '3月', '4月', '5月', '6月', '7月'],
      axisLine: { lineStyle: { color: '#00f0ff' } },
      axisLabel: { color: '#fff' }
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#00f0ff' } },
      axisLabel: { color: '#fff' },
      splitLine: { lineStyle: { color: 'rgba(0, 240, 255, 0.2)' } }
    },
    series: [
      {
        name: '用户数',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          color: '#00f0ff',
          width: 3,
          shadowColor: 'rgba(0, 240, 255, 0.5)',
          shadowBlur: 10
        },
        itemStyle: {
          color: '#00f0ff',
          borderWidth: 2,
          borderColor: '#fff'
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(0, 240, 255, 0.5)' },
            { offset: 1, color: 'rgba(0, 240, 255, 0.1)' }
          ])
        },
        data: [1200, 1830, 2100, 2560, 2890, 3200, 3650],
        animationDuration: 2000,
        animationEasing: 'cubicOut'
      }
    ]
  }

  lineChart.setOption(option)
}

const initPieChart = () => {
  if (!pieChartRef.value) return

  pieChart = echarts.init(pieChartRef.value)

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(0, 20, 50, 0.8)',
      borderColor: '#00f0ff',
      textStyle: { color: '#fff' }
    },
    legend: {
      orient: 'vertical',
      right: '10%',
      top: 'center',
      textStyle: { color: '#fff' }
    },
    series: [
      {
        name: '消息类型',
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['35%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#0a1628',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold',
            color: '#fff'
          }
        },
        labelLine: { show: false },
        data: [
          { value: 45, name: '文字消息', itemStyle: { color: '#00f0ff' } },
          { value: 25, name: '图片消息', itemStyle: { color: '#00ff88' } },
          { value: 15, name: '语音消息', itemStyle: { color: '#ff6b6b' } },
          { value: 15, name: '视频消息', itemStyle: { color: '#ffd93d' } }
        ],
        animationType: 'scale',
        animationEasing: 'elasticOut',
        animationDuration: 1500
      }
    ]
  }

  pieChart.setOption(option)
}

const initGlobeChart = () => {
  if (!globeChartRef.value) return

  const container = globeChartRef.value
  const width = container.clientWidth || 600
  const height = container.clientHeight || 400

  if (threeJsGlobe) {
    threeJsGlobe.dispose()
  }

  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000)
  camera.position.z = 3

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setSize(width, height)
  renderer.setPixelRatio(window.devicePixelRatio)
  container.appendChild(renderer.domElement)

  const globeGeometry = new THREE.SphereGeometry(1, 64, 64)
  const globeMaterial = new THREE.MeshPhongMaterial({
    color: 0x0d2a5c,
    emissive: 0x1a3a6e,
    specular: 0x00f0ff,
    shininess: 25,
    wireframe: false,
    transparent: true,
    opacity: 0.9
  })
  const globe = new THREE.Mesh(globeGeometry, globeMaterial)
  scene.add(globe)

  const wireframeGeometry = new THREE.SphereGeometry(1.001, 32, 32)
  const wireframeMaterial = new THREE.MeshBasicMaterial({
    color: 0x00f0ff,
    wireframe: true,
    transparent: true,
    opacity: 0.15
  })
  const wireframe = new THREE.Mesh(wireframeGeometry, wireframeMaterial)
  scene.add(wireframe)

  const atmoGeometry = new THREE.SphereGeometry(1.15, 32, 32)
  const atmoMaterial = new THREE.MeshBasicMaterial({
    color: 0x00f0ff,
    transparent: true,
    opacity: 0.08,
    side: THREE.BackSide
  })
  const atmosphere = new THREE.Mesh(atmoGeometry, atmoMaterial)
  scene.add(atmosphere)

  const ambientLight = new THREE.AmbientLight(0x404040, 1.5)
  scene.add(ambientLight)

  const pointLight = new THREE.PointLight(0x00f0ff, 2, 10)
  pointLight.position.set(5, 3, 5)
  scene.add(pointLight)

  const backLight = new THREE.PointLight(0xff4757, 1, 10)
  backLight.position.set(-5, -3, -5)
  scene.add(backLight)

  const cityData = [
    { name: '北京', lat: 39.92, lng: 116.46, size: 0.08 },
    { name: '上海', lat: 31.22, lng: 121.48, size: 0.07 },
    { name: '广州', lat: 23.16, lng: 113.23, size: 0.06 },
    { name: '深圳', lat: 22.62, lng: 114.07, size: 0.05 },
    { name: '成都', lat: 30.67, lng: 104.06, size: 0.05 },
    { name: '杭州', lat: 30.26, lng: 120.19, size: 0.04 },
    { name: '武汉', lat: 30.52, lng: 114.31, size: 0.05 },
    { name: '西安', lat: 34.27, lng: 108.95, size: 0.04 },
    { name: '南京', lat: 32.04, lng: 118.78, size: 0.04 },
    { name: '重庆', lat: 29.56, lng: 106.55, size: 0.05 },
    { name: '纽约', lat: 40.71, lng: -74.00, size: 0.06 },
    { name: '伦敦', lat: 51.51, lng: -0.13, size: 0.05 },
    { name: '东京', lat: 35.69, lng: 139.69, size: 0.06 },
    { name: '悉尼', lat: -33.87, lng: 151.21, size: 0.04 }
  ]

  const cityMarkers = []
  cityData.forEach(city => {
    const phi = (90 - city.lat) * (Math.PI / 180)
    const theta = (city.lng + 180) * (Math.PI / 180)
    const x = -1 * Math.sin(phi) * Math.cos(theta)
    const y = Math.cos(phi)
    const z = Math.sin(phi) * Math.sin(theta)

    const markerGeometry = new THREE.SphereGeometry(city.size, 16, 16)
    const markerMaterial = new THREE.MeshBasicMaterial({
      color: 0xff4757,
      transparent: true,
      opacity: 1
    })
    const marker = new THREE.Mesh(markerGeometry, markerMaterial)
    marker.position.set(x, y, z)
    scene.add(marker)

    const glowGeometry = new THREE.SphereGeometry(city.size * 2, 16, 16)
    const glowMaterial = new THREE.MeshBasicMaterial({
      color: 0xff4757,
      transparent: true,
      opacity: 0.3
    })
    const glow = new THREE.Mesh(glowGeometry, glowMaterial)
    glow.position.set(x, y, z)
    scene.add(glow)

    cityMarkers.push({ marker, glow, phi, theta })
  })

  const connectionData = [
    [0, 10],
    [1, 11],
    [2, 12],
    [3, 13]
  ]

  connectionData.forEach(([from, to]) => {
    const fromCity = cityData[from]
    const toCity = cityData[to]
    const fromPhi = (90 - fromCity.lat) * (Math.PI / 180)
    const fromTheta = (fromCity.lng + 180) * (Math.PI / 180)
    const toPhi = (90 - toCity.lat) * (Math.PI / 180)
    const toTheta = (toCity.lng + 180) * (Math.PI / 180)

    const fromVec = new THREE.Vector3(
      -1 * Math.sin(fromPhi) * Math.cos(fromTheta),
      Math.cos(fromPhi),
      Math.sin(fromPhi) * Math.sin(fromTheta)
    )
    const toVec = new THREE.Vector3(
      -1 * Math.sin(toPhi) * Math.cos(toTheta),
      Math.cos(toPhi),
      Math.sin(toPhi) * Math.sin(toTheta)
    )

    const midVec = fromVec.clone().add(toVec).multiplyScalar(0.5)
    const distance = fromVec.distanceTo(toVec)
    midVec.normalize().multiplyScalar(1 + distance * 0.3)

    const curve = new THREE.QuadraticBezierCurve3(fromVec, midVec, toVec)
    const points = curve.getPoints(50)
    const lineGeometry = new THREE.BufferGeometry().setFromPoints(points)
    const lineMaterial = new THREE.LineBasicMaterial({
      color: 0x00f0ff,
      transparent: true,
      opacity: 0.6
    })
    const line = new THREE.Line(lineGeometry, lineMaterial)
    scene.add(line)
  })

  let isDragging = false
  let previousMousePosition = { x: 0, y: 0 }
  let rotationVelocity = { x: 0, y: 0.002 }

  container.addEventListener('mousedown', (e) => {
    isDragging = true
    previousMousePosition = { x: e.clientX, y: e.clientY }
  })

  container.addEventListener('mousemove', (e) => {
    if (isDragging) {
      const deltaX = e.clientX - previousMousePosition.x
      const deltaY = e.clientY - previousMousePosition.y
      rotationVelocity.x = deltaY * 0.005
      rotationVelocity.y = deltaX * 0.005
      previousMousePosition = { x: e.clientX, y: e.clientY }
    }
  })

  container.addEventListener('mouseup', () => {
    isDragging = false
    rotationVelocity = { x: 0, y: 0.002 }
  })

  container.addEventListener('mouseleave', () => {
    isDragging = false
    rotationVelocity = { x: 0, y: 0.002 }
  })

  const animate = () => {
    animationId = requestAnimationFrame(animate)

    if (!isDragging) {
      globe.rotation.y += rotationVelocity.y
      wireframe.rotation.y += rotationVelocity.y
      atmosphere.rotation.y += rotationVelocity.y
    }

    cityMarkers.forEach(({ marker, glow }) => {
      marker.material.opacity = 0.7 + Math.sin(Date.now() * 0.003) * 0.3
      glow.material.opacity = 0.15 + Math.sin(Date.now() * 0.003) * 0.1
    })

    renderer.render(scene, camera)
  }

  animate()

  const handleResize = () => {
    const newWidth = container.clientWidth
    const newHeight = container.clientHeight
    camera.aspect = newWidth / newHeight
    camera.updateProjectionMatrix()
    renderer.setSize(newWidth, newHeight)
  }

  window.addEventListener('resize', handleResize)

  threeJsGlobe = {
    dispose: () => {
      if (animationId) cancelAnimationFrame(animationId)
      window.removeEventListener('resize', handleResize)
      container.removeEventListener('mousedown', () => {})
      container.removeEventListener('mousemove', () => {})
      container.removeEventListener('mouseup', () => {})
      container.removeEventListener('mouseleave', () => {})
      renderer.dispose()
      container.removeChild(renderer.domElement)
    }
  }
}

const initBarChart = () => {
  if (!barChartRef.value) return

  barChart = echarts.init(barChartRef.value)

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(0, 20, 50, 0.8)',
      borderColor: '#00f0ff',
      textStyle: { color: '#fff' },
      axisPointer: { type: 'shadow' },
      formatter: '{b}: {c} 次'
    },
    grid: {
      left: '3%',
      right: '3%',
      bottom: '3%',
      top: '8%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: ['智能问答', '天气查询', '毒鸡汤', '群聊', '单聊', '搜索'],
      axisLine: {
        lineStyle: { color: 'rgba(0, 240, 255, 0.5)' }
      },
      axisTick: { show: false },
      axisLabel: {
        color: '#fff',
        fontSize: 11,
        interval: 0,
        formatter: function(value) {
          return value.length > 4 ? value.substring(0, 3) + '..' : value
        }
      }
    },
    yAxis: {
      type: 'value',
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        color: 'rgba(255, 255, 255, 0.6)',
        fontSize: 10
      },
      splitLine: {
        lineStyle: { color: 'rgba(0, 240, 255, 0.1)' }
      }
    },
    series: [
      {
        name: '使用次数',
        type: 'bar',
        barWidth: '45%',
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#00f0ff' },
            { offset: 0.5, color: '#0099ff' },
            { offset: 1, color: '#0066cc' }
          ]),
          borderRadius: [6, 6, 0, 0]
        },
        emphasis: {
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#33f0ff' },
              { offset: 0.5, color: '#22aaff' },
              { offset: 1, color: '#1188ee' }
            ])
          }
        },
        label: {
          show: true,
          position: 'top',
          distance: 8,
          color: '#00f0ff',
          fontSize: 11,
          fontWeight: 'bold',
          formatter: '{c}',
          shadowColor: 'rgba(0, 240, 255, 0.5)',
          shadowBlur: 10
        },
        data: [
          {
            value: 4560,
            itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#00f0ff' },
              { offset: 1, color: '#00a0ff' }
            ])}
          },
          {
            value: 3890,
            itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#00e8ff' },
              { offset: 1, color: '#0090ff' }
            ])}
          },
          {
            value: 3450,
            itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#00e0ff' },
              { offset: 1, color: '#0080ff' }
            ])}
          },
          {
            value: 2890,
            itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#00d0ff' },
              { offset: 1, color: '#0070ff' }
            ])}
          },
          {
            value: 2340,
            itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#00c0ff' },
              { offset: 1, color: '#0060ff' }
            ])}
          },
          {
            value: 1890,
            itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#00b0ff' },
              { offset: 1, color: '#0050ff' }
            ])}
          }
        ],
        animationDuration: 2000,
        animationEasing: 'elasticOut',
        animationDelay: function(idx) {
          return idx * 100
        }
      }
    ]
  }

  barChart.setOption(option)
}

const initWordCloud = () => {
  if (!wordCloudRef.value) return

  const words = [
    { name: '人工智能', value: 1500 },
    { name: '机器学习', value: 1200 },
    { name: '深度学习', value: 1100 },
    { name: '自然语言处理', value: 950 },
    { name: '智能问答', value: 890 },
    { name: '聊天机器人', value: 850 },
    { name: '语音识别', value: 780 },
    { name: '图像识别', value: 720 },
    { name: '大数据', value: 680 },
    { name: '云计算', value: 620 },
    { name: '区块链', value: 550 },
    { name: '物联网', value: 510 },
    { name: '5G网络', value: 480 },
    { name: '边缘计算', value: 420 },
    { name: '量子计算', value: 380 },
    { name: '元宇宙', value: 350 },
    { name: '自动驾驶', value: 320 },
    { name: '智能家居', value: 290 },
    { name: '可穿戴设备', value: 260 },
    { name: 'AR增强现实', value: 230 },
    { name: 'VR虚拟现实', value: 210 },
    { name: '数字孪生', value: 180 },
    { name: '网络安全', value: 160 },
    { name: '数据挖掘', value: 140 },
    { name: '算法优化', value: 120 }
  ]

  const width = wordCloudRef.value.offsetWidth || 300
  const height = wordCloudRef.value.offsetHeight || 250

  wordCloudRef.value.innerHTML = ''

  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  wordCloudRef.value.appendChild(canvas)

  const ctx = canvas.getContext('2d')
  const colors = ['#00f0ff', '#00ff88', '#ff6b6b', '#ffd93d', '#a855f7', '#3b82f6']

  const drawWordCloud = () => {
    ctx.clearRect(0, 0, width, height)

    const centerX = width / 2
    const centerY = height / 2

    words.forEach((word, index) => {
      const angle = (index / words.length) * Math.PI * 2
      const radius = Math.min(width, height) * 0.25 + Math.random() * Math.min(width, height) * 0.15
      const x = centerX + Math.cos(angle) * radius * (0.5 + Math.random() * 0.5)
      const y = centerY + Math.sin(angle) * radius * (0.5 + Math.random() * 0.5)

      const fontSize = Math.min(36, Math.max(12, word.value / 30))
      const color = colors[index % colors.length]

      ctx.save()
      ctx.font = `bold ${fontSize}px "Microsoft YaHei", sans-serif`
      ctx.fillStyle = color
      ctx.shadowColor = color
      ctx.shadowBlur = 10
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillText(word.name, x, y)
      ctx.restore()
    })
  }

  drawWordCloud()
}

const handleResize = () => {
  if (lineChart) lineChart.resize()
  if (pieChart) pieChart.resize()
  if (barChart) barChart.resize()
  initWordCloud()
  initGlobeChart()
}

onMounted(() => {
  updateTime()
  setInterval(updateTime, 1000)

  setTimeout(() => {
    initLineChart()
    initPieChart()
    initGlobeChart()
    initBarChart()
    initWordCloud()
  }, 100)

  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (lineChart) lineChart.dispose()
  if (pieChart) pieChart.dispose()
  if (globeChart) globeChart.dispose()
  if (barChart) barChart.dispose()
  if (threeJsGlobe) threeJsGlobe.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.data-screen {
  width: 100vw;
  height: 100vh;
  background: linear-gradient(135deg, #0a1628 0%, #1a2a4a 50%, #0a1628 100%);
  color: #fff;
  overflow: hidden;
  font-family: 'Microsoft YaHei', 'PingFang SC', sans-serif;
}

.screen-header {
  height: 80px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 40px;
  background: linear-gradient(180deg, rgba(0, 240, 255, 0.15) 0%, transparent 100%);
  border-bottom: 1px solid rgba(0, 240, 255, 0.3);
}

.screen-header h1 {
  font-size: 28px;
  font-weight: 600;
  background: linear-gradient(90deg, #00f0ff, #00ff88);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 0 30px rgba(0, 240, 255, 0.5);
  letter-spacing: 4px;
}

.header-time {
  font-size: 18px;
  color: #00f0ff;
  font-weight: 500;
  letter-spacing: 2px;
}

.screen-content {
  display: grid;
  grid-template-columns: 1fr 1.5fr 1fr;
  gap: 20px;
  height: calc(100vh - 80px - 80px);
  padding: 20px;
}

.content-left,
.content-right {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.content-center {
  display: flex;
  flex-direction: column;
}

.chart-card {
  background: rgba(0, 20, 50, 0.6);
  border: 1px solid rgba(0, 240, 255, 0.3);
  border-radius: 15px;
  padding: 20px;
  backdrop-filter: blur(10px);
  box-shadow: 0 0 20px rgba(0, 240, 255, 0.1), inset 0 0 30px rgba(0, 240, 255, 0.05);
  animation: fadeIn 0.8s ease-out;
}

.chart-card h3 {
  font-size: 16px;
  color: #00f0ff;
  margin-bottom: 15px;
  padding-left: 10px;
  border-left: 3px solid #00f0ff;
  letter-spacing: 2px;
}

.globe-card {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.globe-card h3 {
  flex-shrink: 0;
}

.bar-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 280px;
}

.bar-card h3 {
  flex-shrink: 0;
}

.chart-container {
  width: 100%;
  height: 200px;
}

.globe-container {
  flex: 1;
  min-height: 300px;
}

.wordcloud-container {
  height: 250px;
  position: relative;
}

.content-left .chart-card:nth-child(1) {
  animation-delay: 0.1s;
}

.content-left .chart-card:nth-child(2) {
  animation-delay: 0.2s;
}

.content-right .chart-card:nth-child(1) {
  animation-delay: 0.3s;
}

.content-right .chart-card:nth-child(2) {
  animation-delay: 0.4s;
}

.globe-card {
  animation: fadeIn 0.8s ease-out 0.2s both;
}

.screen-footer {
  height: 80px;
  display: flex;
  justify-content: space-around;
  align-items: center;
  background: linear-gradient(180deg, transparent 0%, rgba(0, 240, 255, 0.1) 100%);
  border-top: 1px solid rgba(0, 240, 255, 0.3);
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.stat-label {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.7);
  letter-spacing: 2px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #00f0ff;
  text-shadow: 0 0 20px rgba(0, 240, 255, 0.5);
  font-family: 'Orbitron', 'Microsoft YaHei', sans-serif;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 1200px) {
  .screen-content {
    grid-template-columns: 1fr 1fr;
    grid-template-rows: auto auto;
  }

  .content-center {
    grid-column: 1 / -1;
    grid-row: 1;
  }

  .content-left,
  .content-right {
    grid-row: 2;
  }
}

@media (max-width: 768px) {
  .screen-content {
    grid-template-columns: 1fr;
    grid-template-rows: auto;
  }

  .content-center {
    grid-column: 1;
    grid-row: auto;
  }

  .screen-header h1 {
    font-size: 18px;
    letter-spacing: 2px;
  }

  .header-time {
    font-size: 14px;
  }

  .stat-value {
    font-size: 20px;
  }
}
</style>