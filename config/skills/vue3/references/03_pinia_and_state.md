# Pinia Setup Store 标准与状态管理选型 (Pinia & State Management)

## 1. Pinia Setup Store 标准模版（强制替代 Option Store）

```typescript
// stores/user.ts
import { ref, computed } from 'vue'
import { defineStore } from 'pinia'

export interface User {
  id: string
  name: string
  email: string
  avatarUrl: string | null
}

// ✅ 强制使用 Setup Store 语法（与 Composition API 风格高度统一）
export const useUserStore = defineStore('user', () => {
  // ref() 代表 state
  const currentUser = ref<User | null>(null)
  const isLoading = ref(false)

  // computed() 代表 getters
  const isLoggedIn = computed(() => currentUser.value !== null)
  const displayName = computed(() => currentUser.value?.name ?? '游客')

  // function 代表 actions
  async function login(email: string, password: string): Promise<void> {
    isLoading.value = true
    try {
      const res = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      })
      if (!res.ok) throw new Error('登录失败')
      currentUser.value = await res.json()
    } finally {
      isLoading.value = false
    }
  }

  function logout(): void {
    currentUser.value = null
  }

  return { currentUser, isLoading, isLoggedIn, displayName, login, logout }
})
```

---

## 2. 组件内消费 Store 避坑军规

```vue
<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

// 🚨 铁律：响应式数据（state/getters）必须使用 storeToRefs 解构，直接解构会失去响应性！
const { currentUser, isLoading, isLoggedIn } = storeToRefs(userStore)

// ✅ 普通方法与 actions 可直接解构
const { login, logout } = userStore
</script>
```

---

## 3. 状态管理分级选型矩阵

| 状态维度 | 推荐架构方案 | 适用场景与边界 |
| :--- | :--- | :--- |
| **组件局部状态** | `ref` / `reactive` | 仅在单组件内部流转，无需向外传递 |
| **跨层级透传（≤3 层）** | `provide` / `inject` + Composable | 封装紧密内聚的上下文（如表单/树控件） |
| **应用级全局状态** | **Pinia Setup Store** | 用户凭据、购物车、全局配置、权限字典 |
| **服务端请求缓存** | `useFetch` / `useAsyncData` (Nuxt) | 具备自动 SSR 同步、去重与水合能力 |
| **复杂表单与校验** | **VeeValidate** + Zod / Valibot | 强类型表单校验与错误提示状态 |
