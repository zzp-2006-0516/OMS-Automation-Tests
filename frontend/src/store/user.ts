import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { UserInfo } from '@/types'
import { loginApi, registerApi, getMeApi } from '@/api'
import { useTabsStore } from '@/store/tabs'

/** 安全解析 localStorage 中的 JSON，异常时返回兜底值，避免脏数据导致应用无法运行 */
function safeParse<T>(raw: string | null, fallback: T): T {
  if (!raw) return fallback
  try {
    return JSON.parse(raw) as T
  } catch {
    localStorage.removeItem('oms_user')
    return fallback
  }
}

export const useUserStore = defineStore('user', () => {
  const token = ref<string>(localStorage.getItem('oms_token') || '')
  const userInfo = ref<UserInfo | null>(safeParse<UserInfo | null>(localStorage.getItem('oms_user'), null))
  const role = ref<string>(userInfo.value?.role || '')

  const isAdmin = computed(() => role.value === 'admin')
  const isLoggedIn = computed(() => !!token.value)

  function applyLogin(data: { access_token: string; user: UserInfo }) {
    token.value = data.access_token
    userInfo.value = data.user
    role.value = data.user.role
    localStorage.setItem('oms_token', data.access_token)
    localStorage.setItem('oms_user', JSON.stringify(data.user))
    useTabsStore().clear()
  }

  async function login(username: string, password: string) {
    const data = await loginApi(username, password)
    applyLogin(data)
    return data
  }

  async function register(username: string, password: string, confirmPassword: string) {
    const data = await registerApi(username, password, confirmPassword)
    applyLogin(data)
    return data
  }

  async function fetchMe() {
    const data = await getMeApi()
    userInfo.value = data
    role.value = data.role
    localStorage.setItem('oms_user', JSON.stringify(data))
    return data
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    role.value = ''
    localStorage.removeItem('oms_token')
    localStorage.removeItem('oms_user')
    useTabsStore().clear()
  }

  return { token, userInfo, role, isAdmin, isLoggedIn, login, register, fetchMe, logout }
})
