/**
 * API 通信层 — axios 实例与拦截器
 *
 * 所有 API 请求通过此实例发送，自动添加 baseURL 和超时处理。
 */

import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api/v1',
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
})

// 响应拦截器 — 统一错误格式化为 Error
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.detail ||
      error.response?.data?.message ||
      error.message ||
      'Unknown error'
    const normalized = new Error(message)
    normalized.status = error.response?.status
    return Promise.reject(normalized)
  }
)

export default apiClient
