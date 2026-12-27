import axios, { AxiosRequestConfig, AxiosResponse } from 'axios'
import { ElMessage } from 'element-plus'
import type { ApiResponse } from '@/types'

/** 扩展请求配置：silent=true 时不弹全局错误提示，由页面自行展示 */
export interface HttpConfig extends AxiosRequestConfig {
  silent?: boolean
}

// baseURL 留空，走 Vite 代理 /api -> http://localhost:8000，浏览器同源无跨域
const service = axios.create({
  baseURL: '',
  timeout: 15000,
})

service.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('oms_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
      // 公网发布环境下网关会覆盖 Authorization 头，额外用自定义头传递业务 token
      config.headers['X-OMS-Token'] = token
    }
    return config
  },
  (error) => Promise.reject(error),
)

service.interceptors.response.use(
  (response: any) => {
    const res: ApiResponse = response.data
    // 统一返回格式 {code,message,data}；业务错误 code != 200
    if (res && typeof res.code !== 'undefined' && res.code !== 200) {
      if (!response.config?.silent) {
        ElMessage({ message: res.message || '操作失败', type: 'error' })
      }
      return Promise.reject(res)
    }
    return res as unknown as AxiosResponse
  },
  (error: any) => {
    const status = error.response?.status
    const body = error.response?.data
    let msg: string = body?.message
    if (!msg) {
      if (!error.response) {
        // 无响应：后端未启动 / 端口不通 / 代理未生效
        msg = '无法连接后端服务，请确认已在 backend 目录运行 python main.py（http://localhost:8000）'
      } else if (error.code === 'ECONNABORTED') {
        msg = '请求超时，请稍后重试'
      } else if (status >= 500) {
        // Vite 代理在后端未启动时会返回 500
        msg = '后端服务异常或未启动，请确认已在 backend 目录运行 python main.py（http://localhost:8000）'
      } else if (status === 404) {
        msg = '接口不存在或服务地址不正确，请确认后端已在 8000 端口运行'
      } else {
        msg = error.message || '请求失败，请稍后重试'
      }
    }
    const silent = error.config?.silent
    if (status === 401) {
      if (!silent) ElMessage.error(msg)
      localStorage.removeItem('oms_token')
      localStorage.removeItem('oms_user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    } else if (status === 403) {
      if (!silent) ElMessage.error(msg)
    } else if (!silent) {
      ElMessage.error(msg)
    }
    return Promise.reject(body || { code: status || -1, message: msg })
  },
)

/** 统一请求方法：成功返回 data，失败 reject（业务错误体或 axios error） */
export async function http<T = any>(config: HttpConfig): Promise<T> {
  const res = (await service(config as any)) as unknown as ApiResponse<T>
  return res.data
}

export default service
