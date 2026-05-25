<template>
  <div class="news-container">
    <div class="header">
      <h2>新闻管理</h2>
      <el-button type="primary" @click="showCreateModal = true">发布新闻</el-button>
    </div>

    <el-table :data="newsList" border>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="category" label="分类">
        <template #default="scope">
          <el-tag>{{ getCategoryText(scope.row.category) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="source" label="来源" />
      <el-table-column prop="status" label="状态">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'published' ? 'success' : 'warning'">
            {{ scope.row.status === 'published' ? '已发布' : '草稿' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="发布时间" />
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <div class="actions">
            <el-button size="small" @click="editNews(scope.row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteNews(scope.row.id)">删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog title="发布/编辑新闻" :visible.sync="showCreateModal" width="600px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="标题">
          <el-input v-model="form.title" placeholder="请输入新闻标题" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="form.category">
            <el-option label="校园动态" value="campus" />
            <el-option label="学术科研" value="academic" />
            <el-option label="招生就业" value="recruitment" />
            <el-option label="校园文化" value="culture" />
            <el-option label="通知公告" value="notice" />
          </el-select>
        </el-form-item>
        <el-form-item label="来源">
          <el-input v-model="form.source" placeholder="请输入来源" />
        </el-form-item>
        <el-form-item label="摘要">
          <el-textarea v-model="form.summary" :rows="3" placeholder="请输入新闻摘要" />
        </el-form-item>
        <el-form-item label="内容">
          <el-textarea v-model="form.content" :rows="8" placeholder="请输入新闻内容" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status">
            <el-option label="草稿" value="draft" />
            <el-option label="已发布" value="published" />
          </el-select>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showCreateModal = false">取消</el-button>
        <el-button type="primary" @click="saveNews">保存</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { newsApi } from '../api'

const newsList = ref([])
const showCreateModal = ref(false)

const form = reactive({
  id: null,
  title: '',
  category: 'campus',
  source: '',
  summary: '',
  content: '',
  status: 'draft'
})

const loadNews = async () => {
  try {
    const response = await newsApi.list({ page: 1, page_size: 100 })
    if (response.code === 0) {
      newsList.value = response.data.list
    }
  } catch (error) {
    console.error('加载新闻失败:', error)
  }
}

const editNews = (news) => {
  form.id = news.id
  form.title = news.title
  form.category = news.category
  form.source = news.source
  form.summary = news.summary
  form.content = news.content
  form.status = news.status
  showCreateModal.value = true
}

const saveNews = async () => {
  try {
    if (form.id) {
      await newsApi.update(form)
    } else {
      await newsApi.create(form)
    }
    showCreateModal.value = false
    resetForm()
    loadNews()
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const deleteNews = async (id) => {
  if (confirm('确定删除该新闻吗？')) {
    try {
      await newsApi.delete({ id })
      loadNews()
    } catch (error) {
      console.error('删除失败:', error)
    }
  }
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

const resetForm = () => {
  form.id = null
  form.title = ''
  form.category = 'campus'
  form.source = ''
  form.summary = ''
  form.content = ''
  form.status = 'draft'
}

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

.actions {
  display: flex;
  gap: 8px;
  flex-wrap: nowrap;
}
</style>