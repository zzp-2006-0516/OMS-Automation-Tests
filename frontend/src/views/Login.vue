<template>
  <div class="login-wrapper" data-testid="login-page">
    <div class="login-panel">
      <!-- 左侧品牌区 -->
      <div class="brand-side">
        <div class="brand-logo">
          <el-icon :size="34"><ShoppingBag /></el-icon>
        </div>
        <h1 class="brand-title">商品订单管理系统</h1>
        <p class="brand-sub">商品 · 购物车 · 订单 一站式管理</p>
        <ul class="brand-features">
          <li><span class="dot" />管理员：商品管理、全部订单</li>
          <li><span class="dot" />普通用户：商品选购、购物车、我的订单</li>
          <li><span class="dot" />JWT 鉴权 · 角色权限隔离</li>
        </ul>
        <div class="brand-badge">接口可测 · UI 可定位 · 数据场景丰富</div>
      </div>

      <!-- 右侧表单区 -->
      <div class="form-side">
        <h2 class="form-title" data-testid="login-title">欢迎登录</h2>
        <p class="form-subtitle">请输入账号密码进入系统</p>

        <el-alert
          v-if="!backendOnline"
          type="warning"
          show-icon
          :closable="false"
          title="未检测到后端服务：请先在 backend 目录运行 python main.py，然后刷新本页"
          class="backend-alert"
          data-testid="backend-offline-alert"
        />

        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="0"
          size="large"
          data-testid="login-form"
          @keyup.enter="handleLogin"
        >
          <el-form-item prop="username" data-testid="username-form-item">
            <el-input
              v-model="form.username"
              placeholder="请输入用户名"
              clearable
              autocomplete="username"
              data-testid="username-input"
            >
              <template #prefix><el-icon><User /></el-icon></template>
            </el-input>
          </el-form-item>
          <el-form-item prop="password" data-testid="password-form-item">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="请输入密码"
              show-password
              autocomplete="current-password"
              data-testid="password-input"
            >
              <template #prefix><el-icon><Lock /></el-icon></template>
            </el-input>
          </el-form-item>

          <el-alert
            v-if="errorMsg"
            :title="errorMsg"
            type="error"
            show-icon
            :closable="false"
            class="error-alert"
            data-testid="login-error-msg"
          />

          <el-button
            type="primary"
            class="login-btn"
            :loading="loading"
            data-testid="login-submit-btn"
            @click="handleLogin"
          >
            {{ loading ? '登录中...' : '登 录' }}
          </el-button>
        </el-form>

        <div class="form-footer">
          <el-checkbox v-model="rememberMe" data-testid="login-remember-checkbox">
            记住用户名
          </el-checkbox>
          <el-button link type="primary" data-testid="login-goto-register-btn" @click="$router.push('/register')">
            注册新账号
          </el-button>
        </div>

        <div class="tips" data-testid="login-tips">
          <p>测试账号：admin / admin123（管理员）</p>
          <p>user1 / user123（普通用户）</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, FormInstance, FormRules } from 'element-plus'
import { useUserStore } from '@/store/user'
import { useTabsStore } from '@/store/tabs'

const router = useRouter()
const store = useUserStore()
const tabsStore = useTabsStore()

const REMEMBER_KEY = 'oms_remember_username'

const formRef = ref<FormInstance>()
const loading = ref(false)
const errorMsg = ref('')
const rememberMe = ref(false)
const backendOnline = ref(true)

/** 探测后端是否可达（通过被代理的 /api 接口，无需鉴权） */
async function checkBackend() {
  try {
    const res = await fetch('/api/test/get-operation-logs?page=1&page_size=1')
    backendOnline.value = res.ok
  } catch {
    backendOnline.value = false
  }
}

const form = reactive({
  username: '',
  password: '',
})

const rules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

onMounted(() => {
  const saved = (localStorage.getItem(REMEMBER_KEY) || '').trim()
  if (saved) {
    form.username = saved
    rememberMe.value = true
  }
  checkBackend()
})

async function handleLogin() {
  errorMsg.value = ''
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  const username = form.username.trim()
  try {
    await store.login(username, form.password)
    if (rememberMe.value) {
      localStorage.setItem(REMEMBER_KEY, username)
    } else {
      localStorage.removeItem(REMEMBER_KEY)
    }
    tabsStore.clear()
    ElMessage({ message: '登录成功', type: 'success' })
    router.replace(store.isAdmin ? '/admin/goods' : '/goods')
  } catch (e: any) {
    errorMsg.value = e?.message || '登录失败，请检查用户名和密码'
    checkBackend() // 失败后复核后端连通性，便于区分「服务未启动」与「账号密码错误」
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-wrapper {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  box-sizing: border-box;
  background: linear-gradient(135deg, #4f6ef7 0%, #7a5af8 50%, #9d4edd 100%);
}
.login-panel {
  width: 900px;
  max-width: 100%;
  min-height: 520px;
  display: flex;
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 20px 50px rgba(31, 41, 55, 0.35);
}
.brand-side {
  width: 46%;
  padding: 48px 40px;
  color: #fff;
  background: linear-gradient(160deg, #2f4de0 0%, #5b3df0 60%, #7b2ff2 100%);
  display: flex;
  flex-direction: column;
}
.brand-logo {
  width: 60px;
  height: 60px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.16);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 22px;
}
.brand-title {
  font-size: 26px;
  margin: 0 0 10px;
  letter-spacing: 1px;
}
.brand-sub {
  margin: 0 0 28px;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.82);
}
.brand-features {
  list-style: none;
  padding: 0;
  margin: 0;
  flex: 1;
}
.brand-features li {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.92);
  margin-bottom: 14px;
}
.dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #7cf7c9;
  flex-shrink: 0;
}
.brand-badge {
  align-self: flex-start;
  margin-top: 20px;
  padding: 6px 12px;
  font-size: 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.16);
  color: #e8e6ff;
}
.form-side {
  width: 54%;
  padding: 48px 44px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.form-title {
  margin: 0 0 6px;
  font-size: 24px;
  color: #1f2d3d;
}
.form-subtitle {
  margin: 0 0 26px;
  font-size: 13px;
  color: #909399;
}
.login-btn {
  width: 100%;
  height: 44px;
  font-size: 15px;
  letter-spacing: 2px;
}
.error-alert {
  margin-bottom: 14px;
}
.backend-alert {
  margin-bottom: 14px;
}
.form-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 14px;
}
.tips {
  margin-top: 22px;
  padding: 12px 14px;
  border-radius: 8px;
  background: #f7f8fc;
  font-size: 12px;
  color: #7a8296;
  line-height: 1.9;
}
.tips p {
  margin: 0;
}
@media (max-width: 820px) {
  .login-panel {
    width: 420px;
    min-height: auto;
  }
  .brand-side {
    display: none;
  }
  .form-side {
    width: 100%;
    padding: 36px 28px;
  }
}
</style>
