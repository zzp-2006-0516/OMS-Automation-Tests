import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface NavTab {
  path: string
  title: string
}

const STORAGE_KEY = 'oms_tabs'

/** 将路由路径转为可用于 data-testid 的稳定 key，如 /admin/goods -> admin-goods */
export function tabKey(path: string): string {
  return path.replace(/^\//, '').replace(/\//g, '-')
}

function safeParse(raw: string | null): NavTab[] {
  if (!raw) return []
  try {
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed : []
  } catch {
    localStorage.removeItem(STORAGE_KEY)
    return []
  }
}

export const useTabsStore = defineStore('tabs', () => {
  const tabs = ref<NavTab[]>(safeParse(localStorage.getItem(STORAGE_KEY)))

  function persist() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(tabs.value))
  }

  function addTab(path: string, title: string) {
    if (!path || !title) return
    if (!tabs.value.some((t) => t.path === path)) {
      tabs.value.push({ path, title })
      persist()
    }
  }

  function removeTab(path: string) {
    tabs.value = tabs.value.filter((t) => t.path !== path)
    persist()
  }

  function clear() {
    tabs.value = []
    localStorage.removeItem(STORAGE_KEY)
  }

  return { tabs, addTab, removeTab, clear }
})
