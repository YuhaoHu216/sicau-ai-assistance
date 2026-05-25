<template>
  <div class="spider-container">
    <el-tabs v-model="activeTab" @tab-change="onTabChange">
      <el-tab-pane label="爬虫源管理" name="sources">
        <div class="tab-header">
          <div class="header-left">
            <el-input v-model="sourceSearch" placeholder="搜索名称或网址" clearable style="width:260px" @keyup.enter="loadSources" />
            <el-button type="primary" style="margin-left:12px" @click="loadSources">搜索</el-button>
          </div>
          <el-button type="primary" @click="openSourceDialog()">添加爬虫源</el-button>
        </div>

        <el-table :data="sources" border v-loading="sourceLoading">
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column prop="name" label="名称" min-width="140" />
          <el-table-column prop="target_url" label="目标网址" min-width="200" show-overflow-tooltip />
          <el-table-column label="启用" width="80" align="center">
            <template #default="scope">
              <el-switch :model-value="!!scope.row.enabled" @change="(v) => toggleSource(scope.row.id, v)" />
            </template>
          </el-table-column>
          <el-table-column prop="version" label="版本" width="80" />
          <el-table-column prop="created_at" label="创建时间" width="160" />
          <el-table-column label="操作" width="280" fixed="right">
            <template #default="scope">
              <div class="actions">
                <el-button size="small" @click="openSourceDialog(scope.row)">编辑</el-button>
                <el-button size="small" @click="openPreviewDialog(scope.row)">预览</el-button>
                <el-button size="small" @click="openVersionDialog(scope.row)">版本</el-button>
                <el-button size="small" type="danger" @click="deleteSource(scope.row.id)">删除</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <el-pagination
          v-if="sourceTotal > 0"
          style="margin-top:16px;justify-content:flex-end"
          background layout="total, prev, pager, next"
          :total="sourceTotal" :page-size="sourcePageSize"
          :current-page="sourcePage" @current-change="loadSources"
        />
      </el-tab-pane>

      <el-tab-pane label="采集任务" name="tasks">
        <div class="tab-header">
          <div class="header-left">
            <el-select v-model="taskStatusFilter" placeholder="全部状态" clearable style="width:150px" @change="loadTasks">
              <el-option label="排队中" value="queued" />
              <el-option label="执行中" value="running" />
              <el-option label="已暂停" value="paused" />
              <el-option label="已完成" value="completed" />
              <el-option label="失败" value="failed" />
            </el-select>
          </div>
          <el-button type="primary" @click="showTaskModal = true">创建任务</el-button>
        </div>

        <el-table :data="tasks" border v-loading="taskLoading">
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column prop="keyword" label="关键词" min-width="120" />
          <el-table-column label="爬虫源" min-width="140">
            <template #default="scope">{{ getSourceName(scope.row.spider_source_id) }}</template>
          </el-table-column>
          <el-table-column label="状态" width="90">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)" size="small">
                {{ getStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="进度" width="150">
            <template #default="scope">
              <el-progress :percentage="scope.row.progress || 0" :stroke-width="8" :show-text="true" />
            </template>
          </el-table-column>
          <el-table-column prop="result_count" label="结果数" width="80" />
          <el-table-column label="失败原因" min-width="160" show-overflow-tooltip>
            <template #default="scope">
              <span v-if="scope.row.error_message" style="color:#f56c6c">{{ scope.row.error_message }}</span>
              <span v-else style="color:#999">-</span>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="创建时间" width="160" />
          <el-table-column label="操作" width="240" fixed="right">
            <template #default="scope">
              <div class="actions">
                <el-button v-if="scope.row.status === 'running'" size="small" type="warning" @click="pauseTask(scope.row.id)">暂停</el-button>
                <el-button v-if="scope.row.status === 'paused'" size="small" type="success" @click="resumeTask(scope.row.id)">恢复</el-button>
                <el-button v-if="scope.row.status === 'running' || scope.row.status === 'paused'" size="small" type="danger" @click="stopTask(scope.row.id)">终止</el-button>
                <el-button v-if="scope.row.status === 'failed' || scope.row.status === 'paused'" size="small" @click="retryTask(scope.row.id)">重试</el-button>
                <el-button size="small" type="danger" @click="deleteTask(scope.row.id)">删除</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <el-pagination
          v-if="taskTotal > 0"
          style="margin-top:16px;justify-content:flex-end"
          background layout="total, prev, pager, next"
          :total="taskTotal" :page-size="taskPageSize"
          :current-page="taskPage" @current-change="loadTasks"
        />
      </el-tab-pane>
    </el-tabs>

    <!-- 爬虫源编辑弹窗 -->
    <el-dialog v-model="showSourceModal" :title="editingSource.id ? '编辑爬虫源' : '添加爬虫源'" width="750px" destroy-on-close>
      <el-form :model="sourceForm" label-width="100px">
        <el-form-item label="名称">
          <el-input v-model="sourceForm.name" placeholder="请输入爬虫源名称" />
        </el-form-item>
        <el-form-item label="目标网址">
          <el-input v-model="sourceForm.target_url" placeholder="请输入目标网址" />
        </el-form-item>
        <el-form-item label="请求头(JSON)">
          <JsonEditor v-model="sourceForm.headers" :height="120" />
        </el-form-item>
        <el-form-item label="解析规则(JSON)">
          <JsonEditor v-model="sourceForm.parse_rules" :height="150" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showSourceModal = false">取消</el-button>
        <el-button @click="saveSourceVersion">保存版本</el-button>
        <el-button type="primary" @click="saveSource">保存</el-button>
      </template>
    </el-dialog>

    <!-- 规则预览弹窗 -->
    <el-dialog v-model="showPreviewModal" title="规则预览" width="750px" destroy-on-close>
      <el-form label-width="100px">
        <el-form-item label="测试URL">
          <el-input v-model="previewUrl" placeholder="输入测试网址" />
        </el-form-item>
      </el-form>
      <el-button type="primary" @click="doPreview" :loading="previewLoading">测试解析</el-button>
      <div v-if="previewResult" class="preview-result">
        <h4>解析结果</h4>
        <pre>{{ JSON.stringify(previewResult, null, 2) }}</pre>
      </div>
      <div v-if="previewError" class="preview-error">{{ previewError }}</div>
    </el-dialog>

    <!-- 版本历史弹窗 -->
    <el-dialog v-model="showVersionModal" title="版本历史" width="650px">
      <el-table :data="versions" border>
        <el-table-column prop="version" label="版本" width="100" />
        <el-table-column label="当前" width="80">
          <template #default="scope">
            <el-tag v-if="scope.row.is_active" type="success" size="small">当前</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="保存时间" width="170" />
        <el-table-column label="操作" width="100">
          <template #default="scope">
            <el-button v-if="!scope.row.is_active" size="small" @click="rollbackVersion(scope.row.id)">回滚</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 创建任务弹窗 -->
    <el-dialog v-model="showTaskModal" title="创建采集任务" width="550px" destroy-on-close>
      <el-form :model="taskForm" label-width="100px">
        <el-form-item label="关键词">
          <el-input v-model="taskForm.keyword" placeholder="请输入采集关键词" />
        </el-form-item>
        <el-form-item label="选择爬虫源">
          <el-select v-model="taskForm.spider_source_id" placeholder="请选择" style="width:100%">
            <el-option v-for="src in sourceOptions" :key="src.id" :label="src.name" :value="src.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="采集深度">
          <el-input-number v-model="taskForm.depth" :min="1" :max="10" />
        </el-form-item>
        <el-form-item label="数量上限">
          <el-input-number v-model="taskForm.max_count" :min="1" :max="1000" />
        </el-form-item>
        <el-form-item label="超时(秒)">
          <el-input-number v-model="taskForm.timeout" :min="10" :max="3600" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showTaskModal = false">取消</el-button>
        <el-button type="primary" @click="createTask" :loading="taskCreateLoading">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { spiderApi } from '../api'
import JsonEditor from '../components/JsonEditor.vue'

const activeTab = ref('sources')

// ==================== 爬虫源管理 ====================
const sources = ref([])
const sourceTotal = ref(0)
const sourcePage = ref(1)
const sourcePageSize = ref(10)
const sourceSearch = ref('')
const sourceLoading = ref(false)
const sourceOptions = ref([])

const showSourceModal = ref(false)
const showPreviewModal = ref(false)
const showVersionModal = ref(false)

const editingSource = reactive({ id: null })
const sourceForm = reactive({ id: null, name: '', target_url: '', headers: '{}', parse_rules: '{}' })

const previewUrl = ref('')
const previewResult = ref(null)
const previewError = ref('')
const previewLoading = ref(false)

const versions = ref([])
const versionSourceId = ref(null)

const loadSources = async (p) => {
  if (p) sourcePage.value = p
  sourceLoading.value = true
  try {
    const res = await spiderApi.sourceList({ page: sourcePage.value, page_size: sourcePageSize.value, keyword: sourceSearch.value || undefined })
    if (res.code === 0) {
      sources.value = res.data.list
      sourceTotal.value = res.data.total
    }
  } catch (e) { console.error('加载爬虫源失败:', e) }
  finally { sourceLoading.value = false }
}

const loadSourcesSimple = async () => {
  try {
    const res = await spiderApi.sourcesSimple()
    if (res.code === 0) sourceOptions.value = res.data
  } catch (e) { /* ignore */ }
}

const openSourceDialog = (row) => {
  if (row) {
    editingSource.id = row.id
    sourceForm.id = row.id
    sourceForm.name = row.name
    sourceForm.target_url = row.target_url
    sourceForm.headers = typeof row.headers === 'string' ? row.headers : JSON.stringify(row.headers || {}, null, 2)
    sourceForm.parse_rules = typeof row.parse_rules === 'string' ? row.parse_rules : JSON.stringify(row.parse_rules || {}, null, 2)
  } else {
    editingSource.id = null
    sourceForm.id = null
    sourceForm.name = ''
    sourceForm.target_url = ''
    sourceForm.headers = '{}'
    sourceForm.parse_rules = '{}'
  }
  showSourceModal.value = true
}

const saveSource = async () => {
  try {
    const data = {
      name: sourceForm.name,
      target_url: sourceForm.target_url,
      headers: sourceForm.headers,
      parse_rules: sourceForm.parse_rules
    }
    if (sourceForm.id) {
      data.id = sourceForm.id
      await spiderApi.sourceUpdate(data)
      ElMessage.success('更新成功')
    } else {
      await spiderApi.sourceCreate(data)
      ElMessage.success('创建成功')
    }
    showSourceModal.value = false
    loadSources()
    loadSourcesSimple()
  } catch (e) { ElMessage.error('保存失败') }
}

const saveSourceVersion = async () => {
  if (!sourceForm.id) {
    ElMessage.warning('请先保存爬虫源')
    return
  }
  try {
    await spiderApi.sourceVersionSave({ source_id: sourceForm.id })
    ElMessage.success('版本保存成功')
    loadSources()
  } catch (e) { ElMessage.error('版本保存失败') }
}

const toggleSource = async (id, enabled) => {
  try {
    await spiderApi.sourceUpdate({ id, enabled: enabled ? 1 : 0 })
    loadSources()
    loadSourcesSimple()
  } catch (e) { ElMessage.error('操作失败') }
}

const deleteSource = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该爬虫源吗？', '确认', { type: 'warning' })
    await spiderApi.sourceDelete({ id })
    ElMessage.success('删除成功')
    loadSources()
    loadSourcesSimple()
  } catch (e) { /* cancel or error */ }
}

const openPreviewDialog = (row) => {
  previewUrl.value = row.target_url
  previewResult.value = null
  previewError.value = ''
  showPreviewModal.value = true
}

const doPreview = async () => {
  previewLoading.value = true
  previewError.value = ''
  previewResult.value = null
  try {
    const sourceRow = sources.value.find(s => s.target_url === previewUrl.value) || editingSource
    let parseRules = {}
    try { parseRules = JSON.parse(sourceForm.parse_rules || sourceRow?.parse_rules || '{}') } catch (e) { /* ignore */ }
    let headers = null
    try { headers = JSON.parse(sourceForm.headers || sourceRow?.headers || '{}') } catch (e) { /* ignore */ }

    const res = await spiderApi.sourcePreview({ url: previewUrl.value, parse_rules: parseRules, headers })
    if (res.code === 0) {
      previewResult.value = res.data
      ElMessage.success('预览成功')
    } else {
      previewError.value = typeof res.msg === 'string' ? res.msg : JSON.stringify(res.msg)
    }
  } catch (e) {
    previewError.value = '预览请求失败'
  }
  finally { previewLoading.value = false }
}

const openVersionDialog = (row) => {
  versionSourceId.value = row.id
  loadVersions()
  showVersionModal.value = true
}

const loadVersions = async () => {
  try {
    const res = await spiderApi.sourceVersions({ source_id: versionSourceId.value })
    if (res.code === 0) versions.value = res.data
  } catch (e) { /* ignore */ }
}

const rollbackVersion = async (versionId) => {
  try {
    await ElMessageBox.confirm('确定回滚到此版本吗？当前配置将被覆盖。', '确认回滚', { type: 'warning' })
    await spiderApi.sourceVersionRollback({ source_id: versionSourceId.value, version_id: versionId })
    ElMessage.success('回滚成功')
    loadSources()
    loadVersions()
  } catch (e) { /* cancel or error */ }
}

// ==================== 采集任务 ====================
const tasks = ref([])
const taskTotal = ref(0)
const taskPage = ref(1)
const taskPageSize = ref(10)
const taskStatusFilter = ref('')
const taskLoading = ref(false)
const taskCreateLoading = ref(false)
const showTaskModal = ref(false)

const taskForm = reactive({ keyword: '', spider_source_id: null, depth: 1, max_count: 10, timeout: 300 })

let pollTimer = null

const loadTasks = async (p) => {
  if (p) taskPage.value = p
  taskLoading.value = true
  try {
    const res = await spiderApi.taskList({
      page: taskPage.value,
      page_size: taskPageSize.value,
      status: taskStatusFilter.value || undefined
    })
    if (res.code === 0) {
      tasks.value = res.data.list
      taskTotal.value = res.data.total
    }
  } catch (e) { console.error('加载任务失败:', e) }
  finally { taskLoading.value = false }
}

const createTask = async () => {
  taskCreateLoading.value = true
  try {
    await spiderApi.taskCreate({ ...taskForm })
    ElMessage.success('任务创建成功')
    showTaskModal.value = false
    resetTaskForm()
    loadTasks()
  } catch (e) { ElMessage.error('任务创建失败') }
  finally { taskCreateLoading.value = false }
}

const pauseTask = async (id) => { try { await spiderApi.taskPause({ task_id: id }); ElMessage.success('已暂停'); loadTasks() } catch (e) { ElMessage.error('操作失败') } }
const resumeTask = async (id) => { try { await spiderApi.taskRetry({ task_id: id }); ElMessage.success('已恢复'); loadTasks() } catch (e) { ElMessage.error('操作失败') } }
const stopTask = async (id) => { try { await spiderApi.taskStop({ task_id: id }); ElMessage.success('已终止'); loadTasks() } catch (e) { ElMessage.error('操作失败') } }
const retryTask = async (id) => { try { await spiderApi.taskRetry({ task_id: id }); ElMessage.success('已重新加入队列'); loadTasks() } catch (e) { ElMessage.error('操作失败') } }

const deleteTask = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该任务吗？', '确认', { type: 'warning' })
    await spiderApi.taskDelete({ task_id: id })
    ElMessage.success('删除成功')
    loadTasks()
  } catch (e) { /* cancel or error */ }
}

const getSourceName = (id) => {
  const src = sourceOptions.value.find(s => s.id === id)
  return src ? src.name : `ID:${id}`
}

const getStatusType = (s) => ({ queued: 'warning', running: 'primary', paused: 'info', completed: 'success', failed: 'danger' }[s] || 'info')
const getStatusText = (s) => ({ queued: '排队中', running: '执行中', paused: '已暂停', completed: '已完成', failed: '失败' }[s] || s)

const resetTaskForm = () => {
  taskForm.keyword = ''
  taskForm.spider_source_id = null
  taskForm.depth = 1
  taskForm.max_count = 10
  taskForm.timeout = 300
}

const onTabChange = (tab) => {
  clearInterval(pollTimer)
  if (tab === 'tasks') {
    pollTimer = setInterval(loadTasks, 5000)
  }
}

onMounted(() => {
  loadSources()
  loadSourcesSimple()
  loadTasks()
  if (activeTab.value === 'tasks') {
    pollTimer = setInterval(loadTasks, 5000)
  }
})

onUnmounted(() => { clearInterval(pollTimer) })
</script>

<style scoped>
.spider-container { padding: 20px; }
.tab-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; flex-wrap: wrap; gap: 12px; }
.tab-header h3 { margin: 0; }
.header-left { display: flex; align-items: center; }
.actions { display: flex; gap: 6px; flex-wrap: wrap; }
.preview-result { margin-top: 16px; }
.preview-result pre { background: #f5f7fa; padding: 16px; border-radius: 6px; max-height: 400px; overflow: auto; font-size: 13px; }
.preview-error { margin-top: 16px; padding: 12px; color: #f56c6c; background: #fef0f0; border-radius: 6px; }
</style>
