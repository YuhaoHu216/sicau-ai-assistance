<template>
  <div class="de-container">
    <div class="header">
      <h2>数字员工管理</h2>
      <el-button type="primary" @click="openCreateModal">添加数字员工</el-button>
    </div>

    <el-table :data="employees" border>
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="名称" />
      <el-table-column prop="type" label="类型" />
      <el-table-column prop="description" label="描述" />
      <el-table-column prop="status" label="状态">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'active' ? 'success' : 'warning'">
            {{ scope.row.status === 'active' ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="280">
        <template #default="scope">
          <div class="actions">
            <el-button size="small" @click="editEmployee(scope.row)">编辑</el-button>
            <el-button size="small" @click="manageVersions(scope.row)">版本管理</el-button>
            <el-button size="small" type="danger" @click="deleteEmployee(scope.row.id)">删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog :title="form.id ? `编辑数字员工 #${form.id}` : '添加数字员工'" v-model="showCreateModal">
      <el-form :model="form" label-width="100px">
        <el-form-item v-if="form.id" label="员工ID">
          <el-input v-model="form.id" disabled />
        </el-form-item>
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="请输入名称" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.type">
            <el-option label="天气查询助手" value="weather" />
            <el-option label="毒鸡汤助手" value="dujitang" />
            <el-option label="百度热搜助手" value="hotsearch" />
            <el-option label="随机数生成器" value="random" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="系统提示词">
          <el-input v-model="form.prompt" type="textarea" :rows="5" placeholder="请输入系统提示词" />
        </el-form-item>
        <el-form-item label="关联工具">
          <el-select v-model="form.function_ids" multiple placeholder="请选择工具">
            <el-option v-for="func in functions" :key="func.id" :label="func.name" :value="func.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showCreateModal = false">取消</el-button>
        <el-button type="primary" @click="saveEmployee">保存</el-button>
      </div>
    </el-dialog>

    <el-dialog title="提示词版本管理" v-model="showVersionModal">
      <div v-if="versions.length > 0">
        <el-table :data="versions" border>
          <el-table-column prop="version" label="版本号" />
          <el-table-column prop="created_at" label="创建时间" />
          <el-table-column prop="is_active" label="是否启用">
            <template #default="scope">
              <el-tag v-if="scope.row.is_active" type="success">是</el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作">
            <template #default="scope">
              <el-button size="small" @click="setActiveVersion(scope.row)">设为启用</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
      <el-form :model="versionForm" label-width="100px" style="margin-top: 20px;">
        <el-form-item label="版本号">
          <el-input v-model="versionForm.version" placeholder="如: v1.0" />
        </el-form-item>
        <el-form-item label="提示词内容">
          <el-textarea v-model="versionForm.prompt" :rows="5" />
        </el-form-item>
      </el-form>
      <div slot="footer">
        <el-button @click="showVersionModal = false">关闭</el-button>
        <el-button type="primary" @click="saveVersion">保存版本</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { deApi, functionApi } from '../api'

const employees = ref([])
const functions = ref([])
const showCreateModal = ref(false)
const showVersionModal = ref(false)
const currentDeId = ref(null)
const versions = ref([])

const form = reactive({
  id: null,
  name: '',
  type: '',
  description: '',
  prompt: '',
  function_ids: []
})

const versionForm = reactive({
  version: '',
  prompt: ''
})

const loadEmployees = async () => {
  try {
    const response = await deApi.list({ page: 1, page_size: 100 })
    if (response.code === 0) {
      employees.value = response.data.list
    }
  } catch (error) {
    console.error('加载数字员工失败:', error)
  }
}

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

const editEmployee = (employee) => {
  form.id = employee.id
  form.name = employee.name
  form.type = employee.type
  form.description = employee.description
  form.prompt = employee.prompt
  form.function_ids = employee.function_ids || []
  showCreateModal.value = true
}

const openCreateModal = () => {
  resetForm()
  showCreateModal.value = true
}

const saveEmployee = async () => {
  try {
    const data = {
      ...form,
      function_ids: JSON.stringify(form.function_ids)
    }
    if (form.id) {
      await deApi.update(data)
    } else {
      await deApi.create(data)
    }
    showCreateModal.value = false
    resetForm()
    loadEmployees()
  } catch (error) {
    console.error('保存失败:', error)
  }
}

const deleteEmployee = async (id) => {
  if (confirm('确定删除该数字员工吗？')) {
    try {
      await deApi.delete({ id })
      loadEmployees()
    } catch (error) {
      console.error('删除失败:', error)
    }
  }
}

const manageVersions = async (employee) => {
  currentDeId.value = employee.id
  versionForm.prompt = employee.prompt
  await loadVersions()
  showVersionModal.value = true
}

const loadVersions = async () => {
  try {
    const response = await deApi.versions({ id: currentDeId.value })
    if (response.code === 0) {
      versions.value = response.data
    }
  } catch (error) {
    console.error('加载版本失败:', error)
  }
}

const saveVersion = async () => {
  try {
    await deApi.saveVersion({
      de_id: currentDeId.value,
      version: versionForm.version,
      prompt: versionForm.prompt,
      is_active: true
    })
    versionForm.version = ''
    await loadVersions()
  } catch (error) {
    console.error('保存版本失败:', error)
  }
}

const setActiveVersion = async (version) => {
  try {
    await deApi.saveVersion({
      de_id: currentDeId.value,
      version: version.version,
      prompt: version.prompt,
      is_active: true
    })
    await loadVersions()
  } catch (error) {
    console.error('设置启用版本失败:', error)
  }
}

const resetForm = () => {
  form.id = null
  form.name = ''
  form.type = ''
  form.description = ''
  form.prompt = ''
  form.function_ids = []
}

onMounted(() => {
  loadEmployees()
  loadFunctions()
})
</script>

<style scoped>
.de-container {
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