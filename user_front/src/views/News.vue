<template>
  <div class="news-container">
    <div class="header">
      <h2>校园新闻</h2>
      <el-select v-model="selectedCategory" placeholder="选择分类">
        <el-option label="全部" value="" />
        <el-option label="校园动态" value="campus" />
        <el-option label="学术科研" value="academic" />
        <el-option label="招生就业" value="recruitment" />
        <el-option label="校园文化" value="culture" />
        <el-option label="通知公告" value="notice" />
      </el-select>
    </div>

    <div class="news-list">
      <div 
        v-for="news in newsList" 
        :key="news.id" 
        class="news-card"
        @click="showDetail(news)"
      >
        <div class="news-category">
          <el-tag>{{ getCategoryText(news.category) }}</el-tag>
        </div>
        <h3>{{ news.title }}</h3>
        <p class="news-summary">{{ news.summary }}</p>
        <div class="news-footer">
          <span>{{ news.source }}</span>
          <span>{{ formatDate(news.created_at) }}</span>
        </div>
      </div>
    </div>

    <el-dialog title="新闻详情" :visible.sync="showDetailModal" width="600px">
      <div v-if="currentNews" class="news-detail">
        <h3>{{ currentNews.title }}</h3>
        <div class="detail-meta">
          <el-tag>{{ getCategoryText(currentNews.category) }}</el-tag>
          <span>{{ currentNews.source }}</span>
          <span>{{ formatDate(currentNews.created_at) }}</span>
        </div>
        <div class="detail-content">
          <p>{{ currentNews.content }}</p>
        </div>
      </div>
      <div slot="footer">
        <el-button @click="showDetailModal = false">关闭</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { newsApi } from '../api'

const newsList = ref([])
const selectedCategory = ref('')
const showDetailModal = ref(false)
const currentNews = ref(null)

const loadNews = async () => {
  try {
    const params = { page: 1, page_size: 100 }
    if (selectedCategory.value) {
      params.category = selectedCategory.value
    }
    const response = await newsApi.list(params)
    if (response.code === 0) {
      newsList.value = response.data.list
    }
  } catch (error) {
    console.error('加载新闻失败:', error)
  }
}

const showDetail = (news) => {
  currentNews.value = news
  showDetailModal.value = true
}

const getCategoryText = (category) => {
  const texts = {
    campus: '校园动态',
    academic: '学术科研',
    recruitment: '招生就业',
    culture: '校园文化',
    notice: '通知公告'
  }
  return texts[category] || category
}

const formatDate = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  return `${date.getFullYear()}-${(date.getMonth() + 1).toString().padStart(2, '0')}-${date.getDate().toString().padStart(2, '0')}`
}

watch(selectedCategory, () => {
  loadNews()
})

onMounted(() => {
  loadNews()
})
</script>

<style scoped>
.news-container {
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h2 {
  margin: 0;
}

.news-list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 20px;
}

.news-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  cursor: pointer;
  transition: all 0.3s ease;
}

.news-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

.news-category {
  margin-bottom: 10px;
}

.news-card h3 {
  margin: 0 0 10px;
  font-size: 16px;
  line-height: 1.4;
}

.news-summary {
  margin: 0 0 15px;
  color: #666;
  font-size: 14px;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.news-footer {
  display: flex;
  justify-content: space-between;
  color: #999;
  font-size: 12px;
}

.news-detail h3 {
  margin: 0 0 15px;
  font-size: 20px;
}

.detail-meta {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
  color: #999;
  font-size: 14px;
}

.detail-content {
  line-height: 1.8;
  color: #333;
}

.detail-content p {
  margin: 0;
}
</style>