import axios from 'axios'

// 统一 API Client：
// - 本地开发：默认 baseURL 为空，走 Vite 代理（/api -> 8000）
// - 生产环境（Docker+Nginx）：同样走相对路径 /api，由 Nginx 反代到后端
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '',
  timeout: 30000
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    // 统一归一化错误信息，方便 UI 展示
    const serverMsg = error?.response?.data?.message || error?.response?.data?.detail
    error.userMessage = serverMsg || error.message || '请求失败，请稍后重试'
    return Promise.reject(error)
  }
)

export default api



