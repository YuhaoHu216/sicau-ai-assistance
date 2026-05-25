<template>
  <div class="news-layout">
    <div class="news-left">
      <div class="left-header">
        <h3>新闻信息管理</h3>
      </div>

      <div class="filter-bar">
        <el-input v-model="filters.keyword" placeholder="关键词搜索" clearable style="width:180px" @keyup.enter="searchNews" />
        <el-select v-model="filters.source_id" placeholder="爬虫源" clearable style="width:150px" @change="searchNews">
          <el-option v-for="s in sourceOptions" :key="s.id" :label="s.name" :value="s.id" />
        </el-select>
        <el-date-picker v-model="filters.dateRange" type="daterange" range-separator="至" start-placeholder="开始日期" end-placeholder="结束日期" value-format="YYYY-MM-DD" style="width:260px" @change="searchNews" />
        <el-input v-model="filters.title" placeholder="标题关键词" clearable style="width:160px" @keyup.enter="searchNews" />
        <el-button type="primary" @click="searchNews">搜索</el-button>
        <el-button @click="resetFilters">重置</el-button>
      </div>

      <div class="batch-bar">
        <el-button size="small" type="danger" :disabled="selectedIds.length === 0" @click="batchDelete">批量删除 ({{ selectedIds.length }})</el-button>
        <el-dropdown trigger="click" @command="handleExport">
          <el-button size="small">
            导出 &#9660;
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="markdown">导出 Markdown</el-dropdown-item>
              <el-dropdown-item command="excel">导出 Excel</el-dropdown-item>
              <el-dropdown-item command="json">导出 JSON</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button size="small" @click="showRetentionDialog = true">清理设置</el-button>
      </div>

      <el-table
        :data="newsList" border v-loading="newsLoading"
        @selection-change="onSelectionChange"
        @row-click="selectNews"
        highlight-current-row
        :row-style="rowStyle"
      >
        <el-table-column type="selection" width="45" />
        <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
        <el-table-column label="来源" width="120">
          <template #default="scope">{{ getSourceName(scope.row.spider_source_id) }}</template>
        </el-table-column>
        <el-table-column prop="crawl_time" label="采集时间" width="160" />
      </el-table>

      <el-pagination
        v-if="newsTotal > 0"
        style="margin-top:12px;justify-content:flex-end"
        background layout="total, prev, pager, next"
        :total="newsTotal" :page-size="pageSize"
        :current-page="page" @current-change="onPageChange"
      />
    </div>

    <div class="news-right">
      <template v-if="selectedNews">
        <div class="article-header">
          <h2>{{ selectedNews.title }}</h2>
          <div class="article-meta">
            <span>来源: {{ getSourceName(selectedNews.spider_source_id) }}</span>
            <span>采集时间: {{ selectedNews.crawl_time }}</span>
            <a v-if="selectedNews.source_url" :href="selectedNews.source_url" target="_blank" class="source-link">查看原文</a>
          </div>
        </div>

        <div class="reading-toolbar">
          <el-button-group size="small">
            <el-button @click="copyContent">复制</el-button>
            <el-button @click="exportSingle('markdown')">MD</el-button>
            <el-button @click="exportSingle('excel')">Excel</el-button>
            <el-button @click="exportSingle('json')">JSON</el-button>
          </el-button-group>

          <div class="reading-controls">
            <span class="control-label">字号</span>
            <el-button size="small" circle :disabled="fontSize <= 12" @click="fontSize--">-</el-button>
            <span class="control-value">{{ fontSize }}</span>
            <el-button size="small" circle :disabled="fontSize >= 24" @click="fontSize++">+</el-button>

            <span class="control-label" style="margin-left:16px">行距</span>
            <el-button size="small" circle :disabled="lineHeight <= 1.2" @click="lineHeight -= 0.2">-</el-button>
            <span class="control-value">{{ lineHeight.toFixed(1) }}</span>
            <el-button size="small" circle :disabled="lineHeight >= 3" @click="lineHeight += 0.2">+</el-button>

            <el-switch v-model="darkMode" active-text="夜间" inactive-text="日间" style="margin-left:16px" />
          </div>
        </div>

        <div class="article-content">
          <MarkdownViewer :content="selectedNews.content || selectedNews.raw_content || ''" :font-size="fontSize" :line-height="lineHeight" :dark-mode="darkMode" />
        </div>

        <el-collapse v-if="selectedNews.raw_content" style="margin-top:12px">
          <el-collapse-item title="查看原始文本">
            <pre class="raw-text">{{ selectedNews.raw_content }}</pre>
          </el-collapse-item>
        </el-collapse>
      </template>

      <div v-else class="empty-state">
        <el-empty description="请从左侧列表选择一条新闻查看详情" />
      </div>
    </div>

    <el-dialog v-model="showRetentionDialog" title="采集数据保留设置" width="400px">
      <el-form label-width="100px">
        <el-form-item label="保留天数">
          <el-input-number v-model="retentionDays" :min="0" :max="365" />
          <span style="margin-left:8px;color:#999">0=永久保留</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showRetentionDialog = false">取消</el-button>
        <el-button type="primary" @click="applyRetention">应用</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { spiderApi, newsApi } from '../api'
import MarkdownViewer from '../components/MarkdownViewer.vue'

const newsList = ref([])
const newsTotal = ref(0)
const page = ref(1)
const pageSize = ref(20)
const newsLoading = ref(false)
const selectedNews = ref(null)
const selectedIds = ref([])
const sourceOptions = ref([])

const fontSize = ref(16)
const lineHeight = ref(1.8)
const darkMode = ref(false)

const showRetentionDialog = ref(false)
const retentionDays = ref(0)

const filters = reactive({
  keyword: '',
  source_id: null,
  dateRange: null,
  title: ''
})

const loadSources = async () => {
  try {
    const res = await spiderApi.sourcesSimple()
    if (res.code === 0) sourceOptions.value = res.data
  } catch (e) { /* ignore */ }
}

const loadNews = async () => {
  newsLoading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value,
      keyword: filters.keyword || undefined,
      source_id: filters.source_id || undefined,
      title_keyword: filters.title || undefined
    }
    if (filters.dateRange && filters.dateRange.length === 2) {
      params.date_from = filters.dateRange[0]
      params.date_to = filters.dateRange[1]
    }
    const res = await newsApi.list(params)
    if (res.code === 0) {
      newsList.value = res.data.list
      newsTotal.value = res.data.total
    }
  } catch (e) { console.error('加载新闻失败:', e) }
  finally { newsLoading.value = false }
}

const searchNews = () => { page.value = 1; loadNews() }

const resetFilters = () => {
  filters.keyword = ''
  filters.source_id = null
  filters.dateRange = null
  filters.title = ''
  page.value = 1
  loadNews()
}

const selectNews = (row) => { selectedNews.value = row }

const onSelectionChange = (rows) => { selectedIds.value = rows.map(r => r.id) }

const rowStyle = ({ row }) => {
  return selectedNews.value && row.id === selectedNews.value.id
    ? { background: '#ecf5ff' } : {}
}

const getSourceName = (id) => {
  const src = sourceOptions.value.find(s => s.id === id)
  return src ? src.name : (id ? `ID:${id}` : '-')
}

const copyContent = async () => {
  if (!selectedNews.value) return
  try {
    await navigator.clipboard.writeText(selectedNews.value.content || selectedNews.value.raw_content || '')
    ElMessage.success('已复制到剪贴板')
  } catch (e) { ElMessage.error('复制失败') }
}

const exportSingle = (format) => {
  if (!selectedNews.value) return
  doExport([selectedNews.value], format)
}

const handleExport = (format) => {
  if (selectedIds.value.length === 0) {
    ElMessage.warning('请先选择新闻')
    return
  }
  const items = newsList.value.filter(n => selectedIds.value.includes(n.id))
  doExport(items, format)
}

const onPageChange = (p) => { page.value = p; loadNews() }

const doExport = (items, format) => {
  let blob, filename
  if (format === 'markdown') {
    const md = items.map(n => `# ${n.title}\n\n> 来源: ${getSourceName(n.spider_source_id)} | 采集时间: ${n.crawl_time}\n\n${n.content || n.raw_content || ''}`).join('\n\n---\n\n')
    blob = new Blob([md], { type: 'text/markdown;charset=utf-8' })
    filename = `news_export_${Date.now()}.md`
  } else if (format === 'excel') {
    import('xlsx').then(XLSX => {
      const data = items.map(n => ({ 标题: n.title, 内容: (n.content || n.raw_content || '').substring(0, 500), 来源: getSourceName(n.spider_source_id), 采集时间: n.crawl_time, 原始链接: n.source_url || '' }))
      const ws = XLSX.utils.json_to_sheet(data)
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, 'News')
      XLSX.writeFile(wb, `news_export_${Date.now()}.xlsx`)
    })
    ElMessage.success('导出Excel中...')
    return
  } else {
    blob = new Blob([JSON.stringify(items, null, 2)], { type: 'application/json;charset=utf-8' })
    filename = `news_export_${Date.now()}.json`
  }
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url; a.download = filename
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('导出成功')
}

const batchDelete = async () => {
  try {
    await ElMessageBox.confirm(`确定删除选中的 ${selectedIds.value.length} 条新闻吗？`, '确认批量删除', { type: 'warning' })
    await newsApi.deleteBatch({ ids: selectedIds.value })
    ElMessage.success('批量删除成功')
    selectedIds.value = []
    loadNews()
    if (selectedNews.value && selectedIds.value.includes(selectedNews.value.id)) {
      selectedNews.value = null
    }
  } catch (e) { /* cancel or error */ }
}

const applyRetention = async () => {
  try {
    await spiderApi.sourceUpdate({ retention_days: retentionDays.value })
    ElMessage.success('保留周期已设置')
    showRetentionDialog.value = false
  } catch (e) { ElMessage.error('设置失败') }
}

onMounted(() => {
  loadSources()
  loadNews()
})
</script>

<style scoped>
.news-layout { display: flex; height: calc(100vh - 100px); gap: 0; }
.news-left { width: 42%; min-width: 500px; border-right: 1px solid #e4e7ed; display: flex; flex-direction: column; padding-right: 16px; }
.news-right { flex: 1; overflow-y: auto; padding-left: 16px; }
.left-header { margin-bottom: 12px; }
.left-header h3 { margin: 0; }
.filter-bar { display: flex; gap: 10px; margin-bottom: 12px; flex-wrap: wrap; align-items: center; }
.batch-bar { display: flex; gap: 10px; margin-bottom: 12px; align-items: center; }
.article-header { margin-bottom: 16px; }
.article-header h2 { margin: 0 0 8px 0; font-size: 1.6em; }
.article-meta { color: #909399; font-size: 13px; display: flex; gap: 16px; align-items: center; }
.source-link { color: #409eff; text-decoration: none; }
.reading-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 1px solid #ebeef5; flex-wrap: wrap; gap: 8px; }
.reading-controls { display: flex; align-items: center; gap: 6px; }
.control-label { font-size: 12px; color: #909399; }
.control-value { font-size: 13px; color: #303133; min-width: 24px; text-align: center; }
.article-content { flex: 1; }
.empty-state { display: flex; align-items: center; justify-content: center; height: 100%; }
.raw-text { background: #f5f7fa; padding: 16px; border-radius: 6px; max-height: 400px; overflow: auto; font-size: 13px; white-space: pre-wrap; word-break: break-all; }
</style>
