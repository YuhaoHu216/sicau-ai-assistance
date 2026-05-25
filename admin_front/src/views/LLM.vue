<template>
  <div class="llm-container">
    <div class="header">
      <h2>大模型管理</h2>
      <el-button type="primary" @click="showCreateModal = true">添加模型</el-button>
    </div>

    <el-table :data="models" border>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="模型名称" />
      <el-table-column prop="model_name" label="模型标识" />
      <el-table-column prop="base_url" label="接口地址" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'online' ? 'success' : 'danger'">
            {{ scope.row.status === 'online' ? '在线' : '离线' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="quota_used" label="已用配额" width="120">
        <template #default="scope">
          {{ scope.row.quota_used }} / {{ scope.row.quota_total }}
        </template>
      </el-table-column>
      <el-table-column prop="support_function_call" label="Function Call" width="120">
        <template #default="scope">
          {{ scope.row.support_function_call ? '支持' : '不支持' }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="320">
        <template #default="scope">
          <div class="actions">
            <el-button size="small" @click="checkStatus(scope.row)">检查状态</el-button>
            <el-button size="small" @click="editModel(scope.row)">编辑</el-button>
            <el-button size="small" @click="configureTools(scope.row)">配置工具</el-button>
            <el-button size="small" type="danger" @click="deleteModel(scope.row.id)">删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog title="添加/编辑大模型" v-model="showCreateModal" width="600px">
      <el-form :model="form" label-width="120px">
        <el-form-item label="模型名称">
          <el-input v-model="form.name" placeholder="请输入模型名称" />
        </el-form-item>
        <el-form-item label="模型标识">
          <el-input v-model="form.model_name" placeholder="如: gpt-3.5-turbo" />
        </el-form-item>
        <el-form-item label="接口地址">
          <el-input v-model="form.base_url" placeholder="如: https://api.openai.com/v1" />
        </el-form-item>
        <el-form-item label="API Key">
          <el-input v-model="form.api_key" placeholder="请输入API Key" />
        </el-form-item>
        <el-form-item label="总配额">
          <el-input type="number" v-model="form.quota_total" placeholder="调用次数上限" />
        </el-form-item>
        <el-form-item label="支持Function Call">
          <el-switch v-model="form.support_function_call" />
        </el-form-item>
        <el-form-item label="模型描述">
          <el-input type="textarea" v-model="form.description" placeholder="请输入模型描述" :rows="3" />
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showCreateModal = false">取消</el-button>
        <el-button type="primary" @click="saveModel">保存</el-button>
      </div>
    </el-dialog>

    <el-dialog title="接口状态检查" v-model="showStatusModal" width="500px">
      <div v-if="statusChecking" class="checking">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>正在检查接口状态...</span>
      </div>
      <div v-else class="status-result">
        <el-form label-width="100px">
          <el-form-item label="模型名称">
            <span>{{ statusModel.name }}</span>
          </el-form-item>
          <el-form-item label="接口地址">
            <span>{{ statusModel.base_url }}</span>
          </el-form-item>
          <el-form-item label="检查结果">
            <el-tag :type="statusResult.success ? 'success' : 'danger'">
              {{ statusResult.success ? '连接成功' : '连接失败' }}
            </el-tag>
          </el-form-item>
          <el-form-item label="响应时间">
            <span>{{ statusResult.response_time }}ms</span>
          </el-form-item>
          <el-form-item label="支持的模型">
            <span v-if="statusResult.models">{{ statusResult.models.join(', ') }}</span>
            <span v-else>未知</span>
          </el-form-item>
          <el-form-item label="错误信息">
            <span v-if="statusResult.error" class="error-text">{{ statusResult.error }}</span>
            <span v-else>无</span>
          </el-form-item>
        </el-form>
      </div>
      <div slot="footer">
        <el-button @click="showStatusModal = false">关闭</el-button>
      </div>
    </el-dialog>

    <el-dialog title="配置模型工具" v-model="showToolsModal" width="600px">
      <div class="tools-config">
        <el-form :model="toolsForm" label-width="120px">
          <el-form-item label="关联工具">
            <el-select v-model="toolsForm.function_ids" multiple placeholder="请选择工具">
              <el-option v-for="func in availableFunctions" :key="func.id" :label="func.name" :value="func.id" />
            </el-select>
          </el-form-item>
        </el-form>
        <div class="selected-tools" v-if="toolsForm.function_ids.length > 0">
          <h4>已选工具:</h4>
          <el-tag v-for="funcId in toolsForm.function_ids" :key="funcId" closable @close="removeTool(funcId)">
            {{ getFunctionName(funcId) }}
          </el-tag>
        </div>
      </div>
      <div slot="footer">
        <el-button @click="showToolsModal = false">取消</el-button>
        <el-button type="primary" @click="saveTools">保存配置</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Loading } from '@element-plus/icons-vue'
import { llmApi, functionApi } from '../api'

const models = ref([])
const availableFunctions = ref([])
const showCreateModal = ref(false)
const showStatusModal = ref(false)
const showToolsModal = ref(false)
const statusChecking = ref(false)

const form = reactive({
  id: null,
  name: '',
  model_name: '',
  base_url: '',
  api_key: '',
  quota_total: 10000,
  support_function_call: false,
  description: ''
})

const statusModel = reactive({
  id: null,
  name: '',
  base_url: ''
})

const statusResult = reactive({
  success: false,
  response_time: 0,
  models: [],
  error: ''
})

const toolsForm = reactive({
  model_id: null,
  function_ids: []
})

const loadModels = async () => {
  try {
    const response = await llmApi.list({ page: 1, page_size: 100 })
    if (response.code === 0) {
      models.value = response.data.list
    }
  } catch (error) {
    console.error('加载模型失败:', error)
  }
}

const loadFunctions = async () => {
  try {
    const response = await functionApi.list({ page: 1, page_size: 100 })
    if (response.code === 0) {
      availableFunctions.value = response.data.list
    }
  } catch (error) {
    console.error('加载工具失败:', error)
  }
}

const editModel = (model) => {
  form.id = model.id
  form.name = model.name
  form.model_name = model.model_name
  form.base_url = model.base_url
  form.api_key = model.api_key || ''
  form.quota_total = model.quota_total
  form.support_function_call = Boolean(model.support_function_call)
  form.description = model.description || ''
  showCreateModal.value = true
}

const checkStatus = async (model) => {
  statusModel.id = model.id
  statusModel.name = model.name
  statusModel.base_url = model.base_url
  statusChecking.value = true
  showStatusModal.value = true

  try {
    const response = await llmApi.checkStatus({ id: model.id })

    if (response.code === 0) {
      statusResult.success = response.data.success
      statusResult.response_time = response.data.response_time
      statusResult.models = response.data.available_models || []
      statusResult.error = response.data.error || ''
    } else {
      statusResult.success = false
      statusResult.response_time = 0
      statusResult.models = []
      statusResult.error = response.msg || '未知错误'
    }
  } catch (error) {
    statusResult.success = false
    statusResult.response_time = 0
    statusResult.models = []
    statusResult.error = error.message || '连接失败'
  } finally {
    statusChecking.value = false
  }
}

const configureTools = async (model) => {
  toolsForm.model_id = model.id
  toolsForm.function_ids = model.function_ids ? model.function_ids.split(',').map(id => parseInt(id)) : []
  await loadFunctions()
  showToolsModal.value = true
}

const getFunctionName = (id) => {
  const func = availableFunctions.value.find(f => f.id === id)
  return func ? func.name : `工具${id}`
}

const removeTool = (funcId) => {
  const index = toolsForm.function_ids.indexOf(funcId)
  if (index > -1) {
    toolsForm.function_ids.splice(index, 1)
  }
}

const saveTools = async () => {
  try {
    await llmApi.update({
      id: toolsForm.model_id,
      function_ids: toolsForm.function_ids.join(',')
    })
    showToolsModal.value = false
    loadModels()
    alert('工具配置成功')
  } catch (error) {
    console.error('保存工具配置失败:', error)
    alert('保存失败')
  }
}

const saveModel = async () => {
  try {
    if (form.id) {
      await llmApi.update(form)
    } else {
      await llmApi.create(form)
    }
    showCreateModal.value = false
    resetForm()
    loadModels()
  } catch (error) {
    console.error('保存失败:', error)
    alert('保存失败')
  }
}

const deleteModel = async (id) => {
  if (confirm('确定删除该模型吗？')) {
    try {
      await llmApi.delete({ id })
      loadModels()
    } catch (error) {
      console.error('删除失败:', error)
      alert('删除失败')
    }
  }
}

const resetForm = () => {
  form.id = null
  form.name = ''
  form.model_name = ''
  form.base_url = ''
  form.api_key = ''
  form.quota_total = 10000
  form.support_function_call = false
  form.description = ''
}

onMounted(() => {
  loadModels()
})
</script>

<style scoped>
.llm-container {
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

.checking {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.checking span {
  margin-top: 15px;
}

.status-result {
  padding: 10px;
}

.error-text {
  color: #f56c6c;
}

.tools-config {
  padding: 10px;
}

.selected-tools {
  margin-top: 20px;
}

.selected-tools h4 {
  margin-bottom: 10px;
}

.el-tag {
  margin-right: 8px;
  margin-bottom: 8px;
}

.actions {
  display: flex;
  gap: 8px;
  flex-wrap: nowrap;
}
</style>