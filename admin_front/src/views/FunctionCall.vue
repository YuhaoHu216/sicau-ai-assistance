<template>
  <div class="function-container">
    <div class="header">
      <h2>工具管理</h2>
      <div class="header-buttons">
        <el-button type="success" @click="showSmartCreateModal = true">智能添加工具</el-button>
        <el-button type="primary" @click="showCreateModal = true">添加工具</el-button>
      </div>
    </div>

    <el-table :data="functions" border>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="工具名称" />
      <el-table-column prop="type" label="类型" />
      <el-table-column prop="description" label="描述" />
      <el-table-column prop="api_doc_url" label="API文档地址" />
      <el-table-column prop="llm_model_name" label="关联模型">
        <template #default="scope">
          <el-tag v-if="scope.row.llm_model_id" type="info">{{ scope.row.llm_model_name || '未知模型' }}</el-tag>
          <span v-else>-</span>
        </template>
      </el-table-column>
      <el-table-column prop="enabled" label="状态">
        <template #default="scope">
          <el-tag :type="scope.row.enabled ? 'success' : 'danger'">
            {{ scope.row.enabled ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="250">
        <template #default="scope">
          <div class="actions">
            <el-button size="small" @click="editFunction(scope.row)">编辑</el-button>
            <el-button size="small" @click="testFunction(scope.row)">测试</el-button>
            <el-button size="small" type="danger" @click="deleteFunction(scope.row.id)">删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog title="智能添加工具" v-model="showSmartCreateModal" width="600px">
      <el-form :model="smartForm" label-width="120px">
        <el-form-item label="工具名称">
          <el-input v-model="smartForm.name" placeholder="请输入工具名称" />
        </el-form-item>
        <el-form-item label="工具描述">
          <el-input v-model="smartForm.description" type="textarea" :rows="3" placeholder="请输入工具描述" />
        </el-form-item>
        <el-form-item label="API接口说明地址">
          <el-input v-model="smartForm.api_doc_url" placeholder="如: https://api.52vmy.cn/api/query/itad" />
        </el-form-item>
        <el-form-item label="选择关联模型">
          <el-select v-model="smartForm.llm_model_id" placeholder="请选择大模型" filterable>
            <el-option v-for="model in llmModels" :key="model.id" :label="model.name" :value="model.id">
              <span style="float: left">{{ model.name }}</span>
              <span style="float: right; color: #8492a6; font-size: 12px;">{{ model.model_name }}</span>
            </el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showSmartCreateModal = false">取消</el-button>
        <el-button type="primary" @click="smartCreateFunction">确认添加</el-button>
      </div>
    </el-dialog>

    <el-dialog title="添加/编辑工具" v-model="showCreateModal">
      <el-form :model="form" label-width="100px">
        <el-form-item label="工具名称">
          <el-input v-model="form.name" placeholder="请输入工具名称" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.type">
            <el-option label="天气查询" value="weather" />
            <el-option label="毒鸡汤" value="dujitang" />
            <el-option label="百度热搜" value="hotsearch" />
            <el-option label="随机数" value="random" />
            <el-option label="SQL执行" value="sql" />
            <el-option label="API调用" value="api" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="API接口说明地址">
          <el-input v-model="form.api_doc_url" placeholder="如: https://api.52vmy.cn/api/query/itad" />
        </el-form-item>
        <el-form-item label="关联模型">
          <el-select v-model="form.llm_model_id" placeholder="请选择大模型(可选)" clearable filterable>
            <el-option v-for="model in llmModels" :key="model.id" :label="model.name" :value="model.id">
              <span style="float: left">{{ model.name }}</span>
              <span style="float: right; color: #8492a6; font-size: 12px;">{{ model.model_name }}</span>
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="配置(JSON)">
          <el-textarea v-model="form.config" :rows="5" placeholder='{"url": "..."}' />
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showCreateModal = false">取消</el-button>
        <el-button type="primary" @click="saveFunction">保存</el-button>
      </div>
    </el-dialog>

    <el-dialog title="测试工具" v-model="showTestModal">
      <el-form :model="testForm" label-width="100px">
        <el-form-item label="输入参数(JSON)">
          <el-textarea v-model="testForm.params" :rows="5" placeholder='{"city": "北京"}' />
        </el-form-item>
      </el-form>
      <div v-if="testResult" class="test-result">
        <h4>执行结果：</h4>
        <pre>{{ testResult }}</pre>
      </div>
      <div slot="footer">
        <el-button @click="showTestModal = false">关闭</el-button>
        <el-button type="primary" @click="executeTest">执行测试</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { functionApi, llmApi } from '../api'

const functions = ref([])
const llmModels = ref([])
const showCreateModal = ref(false)
const showSmartCreateModal = ref(false)
const showTestModal = ref(false)
const currentFuncId = ref(null)
const testResult = ref(null)

const form = reactive({
  id: null,
  name: '',
  type: '',
  description: '',
  api_doc_url: '',
  llm_model_id: null,
  config: '{}'
})

const smartForm = reactive({
  name: '',
  description: '',
  api_doc_url: '',
  llm_model_id: null
})

const testForm = reactive({
  params: '{}'
})

const loadFunctions = async () => {
  try {
    const response = await functionApi.list({ page: 1, page_size: 100 })
    if (response.code === 0) {
      functions.value = response.data.list
    }
  } catch (error) {
    console.error('加载工具失败:', error)
  }
}

const loadLlmModels = async () => {
  try {
    const response = await llmApi.list({ page: 1, page_size: 100 })
    if (response.code === 0) {
      llmModels.value = response.data.list
    }
  } catch (error) {
    console.error('加载模型失败:', error)
  }
}

const smartCreateFunction = async () => {
  if (!smartForm.name) {
    alert('请输入工具名称')
    return
  }
  if (!smartForm.description) {
    alert('请输入工具描述')
    return
  }
  if (!smartForm.llm_model_id) {
    alert('请选择关联模型')
    return
  }

  const defaultConfig = {
    url: smartForm.api_doc_url || '',
    method: 'GET',
    description: smartForm.description
  }

  try {
    await functionApi.create({
      name: smartForm.name,
      type: 'api',
      description: smartForm.description,
      api_doc_url: smartForm.api_doc_url || '',
      llm_model_id: smartForm.llm_model_id,
      config: JSON.stringify(defaultConfig)
    })
    showSmartCreateModal.value = false
    resetSmartForm()
    loadFunctions()
    alert('工具创建成功')
  } catch (error) {
    console.error('创建失败:', error)
    alert('创建失败')
  }
}

const editFunction = (func) => {
  form.id = func.id
  form.name = func.name
  form.type = func.type
  form.description = func.description
  form.api_doc_url = func.api_doc_url || ''
  form.llm_model_id = func.llm_model_id || null
  form.config = func.config || '{}'
  showCreateModal.value = true
}

const saveFunction = async () => {
  try {
    if (form.id) {
      await functionApi.update(form)
    } else {
      await functionApi.create(form)
    }
    showCreateModal.value = false
    resetForm()
    loadFunctions()
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const deleteFunction = async (id) => {
  if (confirm('确定删除该工具吗？')) {
    try {
      await functionApi.delete({ id })
      loadFunctions()
    } catch (error) {
      console.error('删除失败:', error)
    }
  }
}

const testFunction = (func) => {
  currentFuncId.value = func.id
  testForm.params = '{}'
  testResult.value = null
  showTestModal.value = true
}

const executeTest = async () => {
  try {
    const params = JSON.parse(testForm.params)
    const response = await functionApi.execute({
      func_id: currentFuncId.value,
      params
    })
    if (response.code === 0) {
      testResult.value = JSON.stringify(response.data.result, null, 2)
    }
  } catch (error) {
    console.error('测试失败:', error)
    testResult.value = `执行失败: ${error.message}`
  }
}

const resetForm = () => {
  form.id = null
  form.name = ''
  form.type = ''
  form.description = ''
  form.api_doc_url = ''
  form.llm_model_id = null
  form.config = '{}'
}

const resetSmartForm = () => {
  smartForm.name = ''
  smartForm.description = ''
  smartForm.api_doc_url = ''
  smartForm.llm_model_id = null
}

onMounted(() => {
  loadFunctions()
  loadLlmModels()
})
</script>

<style scoped>
.function-container {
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

.header-buttons {
  display: flex;
  gap: 10px;
}

.test-result {
  margin-top: 20px;
  padding: 15px;
  background: #f5f5f5;
  border-radius: 8px;
}

.test-result pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
}

.actions {
  display: flex;
  gap: 8px;
  flex-wrap: nowrap;
}
</style>