<template>
  <div class="login-wrapper" data-testid="register-page">
    <div class="login-panel">
      <!-- 左侧品牌区 -->
      <div class="brand-side">
        <div class="brand-logo">
          <el-icon :size="34"><UserFilled /></el-icon>
        </div>
        <h1 class="brand-title">创建新账号</h1>
        <p class="brand-sub">注册后即可选购商品、加入购物车并下单</p>
        <ul class="brand-features">
          <li><span class="dot" />注册账号默认为「普通用户」角色</li>
          <li><span class="dot" />登录后可使用商品选购、购物车、我的订单</li>
          <li><span class="dot" />账号信息仅用于本系统，安全隔离</li>
        </ul>
        <div class="brand-badge">注册成功将自动登录</div>
      </div>

      <!-- 右侧表单区 -->
      <div class="form-side">
        <el-button
          link
          class="back-link"
          data-testid="register-back-btn"
          @click="$router.replace('/login')"
        >
          <el-icon><ArrowLeft /></el-icon>
          返回登录
        </el-button>
        <h2 class="form-title" data-testid="register-title">用户注册</h2>
        <p class="form-subtitle">填写以下信息完成注册</p>

        <el-form
          ref="formRef"
          :model="form"
          :rules="rules"
          label-width="0"
          size="large"
          data-testid="register-form"
          @keyup.enter="handleRegister"
        >
          <el-form-item prop="username" data-testid="register-username-form-item">
            <el-input
              v-model="form.username"
              placeholder="用户名（3-20 位字母、数字或下划线）"
              clearable
              maxlength="20"
              data-testid="register-username-input"
            >
              <template #prefix><el-icon><User /></el-icon></template>
            </el-input>
          </el-form-item>

          <el-form-item prop="password" data-testid="register-password-form-item">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="密码（6-32 位）"
              show-password
              maxlength="32"
              data-testid="register-password-input"
            >
              <template #prefix><el-icon><Lock /></el-icon></template>
            </el-input>
          </el-form-item>

          <div class="strength-row" data-testid="register-strength">
            <div class="strength-bars">
              <span :class="['bar', strength.level >= 1 ? strength.levelClass : '']" />
              <span :class="['bar', strength.level >= 2 ? strength.levelClass : '']" />
              <span :class="['bar', strength.level >= 3 ? strength.levelClass : '']" />
            </div>
            <span class="strength-text" :class="strength.levelClass">
              {{ form.password ? strength.label : '密码强度' }}
            </span>
          </div>

          <el-form-item prop="confirmPassword" data-testid="register-confirm-form-item">
            <el-input
              v-model="form.confirmPassword"
              type="password"
              placeholder="请再次输入密码"
              show-password
              maxlength="32"
              data-testid="register-confirm-input"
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
            data-testid="register-error-msg"
          />

          <el-button
            type="primary"
            class="login-btn"
            :loading="loading"
            data-testid="register-submit-btn"
            @click="handleRegister"
          >
            {{ loading ? '注册中...' : '注 册' }}
          </el-button>
        </el-form>

        <div class="form-footer">
          <span class="footer-tip">注册即表示同意本系统使用约定</span>
          <el-button link type="primary" data-testid="register-goto-login-btn" @click="$router.replace('/login')">
            已有账号？返回登录
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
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

const form = reactive({
  username: '',
  password: '',
  confirmPassword: '',
})

const rules: FormRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度需为 3-20 个字符', trigger: 'blur' },
    {
      pattern: /^[A-Za-z0-9_]+$/,
      message: '用户名只能包含字母、数字和下划线',
      trigger: 'blur',
    },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 32, message: '密码长度需为 6-32 位', trigger: 'blur' },
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    {
      validator: (_r, v, cb) =>
        v !== form.password ? cb(new Error('两次输入的密码不一致')) : cb(),
      trigger: ['blur', 'change'],
    },
  ],
}

// 密码强度：长度 + 字符组合综合评估
const strength = computed(() => {
  const pwd = form.password
  if (!pwd) return { level: 0, label: '密码强度', levelClass: '' }
  let score = 0
  if (pwd.length >= 6) score += 1
  if (/[A-Za-z]/.test(pwd) && /\d/.test(pwd)) score += 1
  if (pwd.length >= 10 || /[^A-Za-z0-9]/.test(pwd)) score += 1
  if (score <= 1) return { level: 1, label: '弱', levelClass: 'weak' }
  if (score === 2) return { level: 2, label: '中', levelClass: 'medium' }
  return { level: 3, label: '强', levelClass: 'strong' }
})

async function handleRegister() {
  errorMsg.value = ''
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  try {
    await store.register(form.username, form.password, form.confirmPassword)
    // 记住用户名，便于下次登录自动填充
    localStorage.setItem(REMEMBER_KEY, form.username)
    tabsStore.clear()
    ElMessage.success('注册成功，已自动登录')
    router.replace(store.isAdmin ? '/admin/goods' : '/goods')
  } catch (e: any) {
    errorMsg.value = e?.message || '注册失败，请稍后重试'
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
  min-height: 540px;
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
  padding: 44px 44px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.back-link {
  align-self: flex-start;
  margin-bottom: 10px;
  font-size: 13px;
  color: #7a8296;
}
.form-title {
  margin: 0 0 6px;
  font-size: 24px;
  color: #1f2d3d;
}
.form-subtitle {
  margin: 0 0 22px;
  font-size: 13px;
  color: #909399;
}
.strength-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: -8px 0 14px;
}
.strength-bars {
  display: flex;
  gap: 4px;
  flex: 1;
}
.bar {
  height: 4px;
  flex: 1;
  border-radius: 2px;
  background: #e4e7ed;
  transition: background 0.2s;
}
.bar.weak {
  background: #f56c6c;
}
.bar.medium {
  background: #e6a23c;
}
.bar.strong {
  background: #67c23a;
}
.strength-text {
  font-size: 12px;
  color: #909399;
  width: 52px;
  text-align: right;
}
.strength-text.weak {
  color: #f56c6c;
}
.strength-text.medium {
  color: #e6a23c;
}
.strength-text.strong {
  color: #67c23a;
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
.form-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 14px;
}
.footer-tip {
  font-size: 12px;
  color: #a8abb2;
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
