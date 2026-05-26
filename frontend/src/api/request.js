import axios from 'axios'
import { ElMessage } from 'element-plus'

const BASE_URL = ''  // 使用相对路径，走 Vite 代理到后端

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' }
})

// 请求拦截：自动附加 Token
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.params = { ...config.params, token }
  }
  return config
})

// 响应拦截：统一错误处理
api.interceptors.response.use(
  res => {
    const d = res.data
    if (d.code === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
      ElMessage.error(d.msg || '未登录，请重新登录')
      return Promise.reject(d)
    }
    if (d.code !== 200) {
      ElMessage.error(d.msg || '请求失败')
      return Promise.reject(d)
    }
    return d
  },
  err => {
    if (err.code === 'ERR_NETWORK' || err.message?.includes('Network')) {
      ElMessage.error('后端服务未启动，请先运行后端：cd backend && python main.py')
    } else {
      ElMessage.error(err.message || '网络错误')
    }
    return Promise.reject(err)
  }
)

export default api
