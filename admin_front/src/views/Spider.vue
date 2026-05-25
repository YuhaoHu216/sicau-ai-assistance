<template>
  <div class="spider-container">
    <el-tabs v-model="activeTab">
      <el-tab-pane label="爬虫源管理" name="sources">
        <div class="tab-header">
          <h3>爬虫源列表</h3>
          <el-button type="primary" @click="showSourceModal = true">添加爬虫源</el-button>
        </div>
        <el-table :data="sources" border>
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="name" label="名称" />
          <el-table-column prop="target_url" label="目标网址" />
          <el-table-column prop="enabled" label="状态">
            <template #default="scope">
              <el-tag :type="scope.row.enabled ? 'success' : 'danger'">
                {{ scope.row.enabled ? '启用' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="version" label="版本" />
          <el-table-column label="操作" width="200">
            <template #default="scope">
              <div class="actions">
                <el-button size="small" @click="editSource(scope.row)">编辑</el-button>
                <el-button size="small" type="danger" @click="deleteSource(scope.row.id)">删除</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <el-tab-pane label="采集任务" name="tasks">
        <div class="tab-header">
          <h3>采集任务列表</h3>
          <el-button type="primary" @click="showTaskModal = true">创建任务</el-button>
        </div>
        <el-table :data="tasks" border>
          <el-table-column prop="id" label="ID" width="80" />
          <el-table-column prop="keyword" label="关键词" />
          <el-table-column prop="spider_source_id" label="爬虫源" />
          <el-table-column prop="status" label="状态">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)">
                {{ getStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="progress" label="进度">
            <template #default="scope">
              <el-progress :percentage="scope.row.progress" :show-text="false" width="80" />
            </template>
          </el-table-column>
          <el-table-column prop="result_count" label="结果数" />
          <el-table-column prop="created_at" label="创建时间" />
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <el-dialog title="添加/编辑爬虫源" :visible.sync="showSourceModal">
      <el-form :model="sourceForm" label-width="100px">
        <el-form-item label="名称">
          <el-input v-model="sourceForm.name" placeholder="请输入爬虫源名称" />
        </el-form-item>
        <el-form-item label="目标网址">
          <el-input v-model="sourceForm.target_url" placeholder="请输入目标网址" />
        </el-form-item>
        <el-form-item label="请求头(JSON)">
          <el-textarea v-model="sourceForm.headers" :rows="3" />
        </el-form-item>
        <el-form-item label="解析规则(JSON)">
          <el-textarea v-model="sourceForm.parse_rules" :rows="5" />
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showSourceModal = false">取消</el-button>
        <el-button type="primary" @click="saveSource">保存</el-button>
      </div>
    </el-dialog>

    <el-dialog title="创建采集任务" :visible.sync="showTaskModal">
      <el-form :model="taskForm" label-width="100px">
        <el-form-item label="关键词">
          <el-input v-model="taskForm.keyword" placeholder="请输入采集关键词" />
        </el-form-item>
        <el-form-item label="选择爬虫源">
          <el-select v-model="taskForm.spider_source_id">
            <el-option v-for="src in sources" :key="src.id" :label="src.name" :value="src.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="采集深度">
          <el-input type="number" v-model="taskForm.depth" placeholder="默认1" />
        </el-form-item>
        <el-form-item label="数量上限">
          <el-input type="number" v-model="taskForm.max_count" placeholder="默认10" />
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showTaskModal = false">取消</el-button>
        <el-button type="primary" @click="createTask">创建</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { spiderApi } from '../api'

const activeTab = ref('sources')
const sources = ref([])
const tasks = ref([])
const showSourceModal = ref(false)
const showTaskModal = ref(false)

const sourceForm = reactive({
  id: null,
  name: '',
  target_url: '',
  headers: '{}',
  parse_rules: '{}'
})

const taskForm = reactive({
  keyword: '',
  spider_source_id: null,
  depth: 1,
  max_count: 10
})

const loadSources = async () => {
  try {
    const response = await spiderApi.sourceList({ page: 1, page_size: 100 })
    if (response.code === 0) {
      sources.value = response.data.list
    }
  } catch (error) {
    console.error('加载爬虫源失败:', error)
  }
}

const loadTasks = async () => {
  try {
    const response = await spiderApi.taskList({ page: 1, page_size: 100 })
    if (response.code === 0) {
      tasks.value = response.data.list
    }
  } catch (error) {
    console.error('加载任务失败:', error)
  }
}

const editSource = (source) => {
  sourceForm.id = source.id
  sourceForm.name = source.name
  sourceForm.target_url = source.target_url
  sourceForm.headers = source.headers || '{}'
  sourceForm.parse_rules = source.parse_rules || '{}'
  showSourceModal.value = true
}

const saveSource = async () => {
  try {
    if (sourceForm.id) {
      await spiderApi.sourceUpdate(sourceForm)
    } else {
      await spiderApi.sourceCreate(sourceForm)
    }
    showSourceModal.value = false
    resetSourceForm()
    loadSources()
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const deleteSource = async (id) => {
  if (confirm('确定删除该爬虫源吗？')) {
    try {
      await spiderApi.sourceDelete({ id })
      loadSources()
    } catch (error) {
      console.error('删除失败:', error)
    }
  }
}

const createTask = async () => {
  try {
    await spiderApi.taskCreate(taskForm)
    showTaskModal.value = false
    resetTaskForm()
    loadTasks()
  } catch (error) {
    console.error('创建任务失败:', error)
  }
}

const getStatusType = (status) => {
  const types = {
    queued: 'warning',
    running: 'primary',
    completed: 'success',
    failed: 'danger'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    queued: '排队中',
    running: '执行中',
    completed: '已完成',
    failed: '失败'
  }
  return texts[status] || status
}

const resetSourceForm = () => {
  sourceForm.id = null
  sourceForm.name = ''
  sourceForm.target_url = ''
  sourceForm.headers = '{}'
  sourceForm.parse_rules = '{}'
}

const resetTaskForm = () => {
  taskForm.keyword = ''
  taskForm.spider_source_id = null
  taskForm.depth = 1
  taskForm.max_count = 10
}

onMounted(() => {
  loadSources()
  loadTasks()
})
</script>

<style scoped>
.spider-container {
  padding: 20px;
}

.tab-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.tab-header h3 {
  margin: 0;
}

.actions {
  display: flex;
  gap: 8px;
  flex-wrap: nowrap;
}
</style>