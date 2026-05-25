import axios from 'axios'

const BASE_URL = 'http://localhost:8889/api'

const instance = axios.create({
  baseURL: BASE_URL,
  timeout: 30000
})

instance.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['token'] = token
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

instance.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    if (error.response?.data?.code === 401 || error.response?.data?.code === 403) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/'
    }
    return Promise.reject(error)
  }
)

export const userApi = {
  login: data => instance.post('/user/login', data),
  logout: () => instance.post('/user/logout'),
  info: () => instance.post('/user/info'),
  list: params => instance.post('/user/list', null, { params }),
  update: data => instance.post('/user/update', data),
  delete: params => instance.post('/user/delete', null, { params }),
  create: data => instance.post('/user/create', data)
}

export const llmApi = {
  list: params => instance.post('/llm/list', null, { params }),
  get: params => instance.post('/llm/get', null, { params }),
  create: data => instance.post('/llm/create', data),
  update: data => instance.post('/llm/update', data),
  delete: params => instance.post('/llm/delete', null, { params }),
  checkStatus: params => instance.post('/llm/check_status', null, { params })
}

export const deApi = {
  list: params => instance.post('/de/list', null, { params }),
  get: params => instance.post('/de/get', null, { params }),
  create: data => instance.post('/de/create', data),
  update: data => instance.post('/de/update', data),
  delete: params => instance.post('/de/delete', null, { params }),
  versions: params => instance.post('/de/versions', null, { params }),
  saveVersion: data => instance.post('/de/save_version', data)
}

export const functionApi = {
  list: params => instance.post('/function/list', null, { params }),
  get: params => instance.post('/function/get', null, { params }),
  create: data => instance.post('/function/create', data),
  update: data => instance.post('/function/update', data),
  delete: params => instance.post('/function/delete', null, { params }),
  execute: data => instance.post('/function/execute', data)
}

export const spiderApi = {
  sourceList: params => instance.post('/spider/source_list', null, { params }),
  sourceGet: params => instance.post('/spider/source_get', null, { params }),
  sourceCreate: data => instance.post('/spider/source_create', data),
  sourceUpdate: data => instance.post('/spider/source_update', data),
  sourceDelete: params => instance.post('/spider/source_delete', null, { params }),
  sourcePreview: data => instance.post('/spider/source_preview', data),
  sourceVersionSave: data => instance.post('/spider/source_version_save', data),
  sourceVersions: params => instance.post('/spider/source_versions', null, { params }),
  sourceVersionRollback: data => instance.post('/spider/source_version_rollback', data),
  sourcesSimple: () => instance.post('/spider/sources_simple'),
  taskCreate: data => instance.post('/spider/task_create', data),
  taskList: params => instance.post('/spider/task_list', null, { params }),
  taskGet: params => instance.post('/spider/task_get', null, { params }),
  taskPause: data => instance.post('/spider/task_pause', data),
  taskStop: data => instance.post('/spider/task_stop', data),
  taskRetry: data => instance.post('/spider/task_retry', data),
  taskDelete: data => instance.post('/spider/task_delete', data),
  newsList: params => instance.post('/spider/news_list', null, { params }),
  newsGet: params => instance.post('/spider/news_get', null, { params }),
}

export const analysisApi = {
  analyze: data => instance.post('/analysis/analyze', data),
  history: params => instance.post('/analysis/history', null, { params }),
  ask: data => instance.post('/analysis/ask', data)
}

export const chatApi = {
  allMessages: () => instance.post('/chat/all_messages')
}

export const safetyApi = {
  detect: data => instance.post('/safety/detect', data),
  saveViolations: data => instance.post('/safety/save_violations', data),
  getViolations: () => instance.post('/safety/get_violations')
}

export const newsApi = {
  list: params => instance.post('/spider/news_list', null, { params }),
  get: params => instance.post('/spider/news_get', null, { params }),
  create: data => instance.post('/spider/news_create', data),
  update: data => instance.post('/spider/news_update', data),
  delete: data => instance.post('/spider/news_delete', data),
  deleteBatch: data => instance.post('/spider/news_delete_batch', data)
}