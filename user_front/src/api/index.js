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
    if (error.response?.data?.code === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/'
    }
    return Promise.reject(error)
  }
)

export const userApi = {
  login: data => instance.post('/user/login', data),
  register: data => instance.post('/user/register', data),
  logout: () => instance.post('/user/logout'),
  info: () => instance.post('/user/info'),
  update: data => instance.post('/user/update', data),
  list: params => instance.post('/user/list', null, { params }),
  getUserByPhone: params => instance.post('/user/get_by_phone', null, { params })
}

export const deApi = {
  list: params => instance.post('/de/list', null, { params }),
  get: params => instance.post('/de/get', null, { params }),
  chat: data => instance.post('/de/chat', data)
}

export const chatApi = {
  createSession: data => instance.post('/chat/create_session', data),
  listSessions: params => instance.post('/chat/list_sessions', null, { params }),
  getSession: params => instance.post('/chat/get_session', null, { params }),
  sendMessage: data => instance.post('/chat/send_message', data),
  getMessages: params => instance.post('/chat/get_messages', null, { params }),
  updateMessage: data => instance.post('/chat/update_message', data),
  deleteMessage: params => instance.post('/chat/delete_message', null, { params }),
  addFriend: data => instance.post('/chat/add_friend', data),
  removeFriend: data => instance.post('/chat/remove_friend', data),
  getFriends: params => instance.post('/chat/get_friends', null, { params }),
  getOrCreateSingleSession: data => instance.post('/chat/get_or_create_single_session', data),
  renameSession: data => instance.post('/chat/rename_session', data),
  deleteSession: data => instance.post('/chat/delete_session', data)
}

export const functionApi = {
  list: params => instance.post('/function/list', null, { params }),
  execute: data => instance.post('/function/execute', data)
}

export const analysisApi = {
  createSession: () => instance.post('/analysis/create_session'),
  listSessions: params => instance.post('/analysis/list_sessions', null, { params }),
  getSession: params => instance.post('/analysis/get_session', null, { params }),
  deleteSession: params => instance.post('/analysis/delete_session', null, { params }),
  analyze: data => instance.post('/analysis/analyze', data),
  ask: data => instance.post('/analysis/ask', data)
}