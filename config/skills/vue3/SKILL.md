---
name: vue3
description: >-
  Vue 3 Composition API + Nuxt 3 + Pinia 现代前端工程规范技能。
  当任务涉及 Vue 3 组件开发、Nuxt 3 全栈应用、Pinia 状态管理或 Vue 生态 TypeScript 架构时自动激活。
  涵盖 script setup 强制规范、Composition API 与 Composable 封装铁律、TypeScript 类型安全、
  Pinia Setup Store 标准、Nuxt 3 目录架构与性能优化、响应式陷阱防范与排障武器库。
---

# Vue 3 / Nuxt 3 / Pinia 现代前端工程规范技能 (Vue3 Skill)

## 概述 (Overview)

本技能定义了在 **Vue 3（Composition API）、Nuxt 3 全栈应用及 Pinia 状态管理**项目中的工业级工程规范。
践行 **"script setup 优先、Composable 封装复用、TypeScript 全覆盖、响应式精准控制"** 的 Vue 3 第一性原理，
吸收 Vue 官方风格指南 Priority A/B 规范、Nuxt 3 官方最佳实践与 Pinia 社区 Setup Store 标准。

---

# 1. 核心铁律与绝对红线 (Core Redlines)

### 🚨 铁律一：强制使用 script setup + TypeScript
- 所有 SFC 组件必须使用 `<script setup lang="ts">`；
- **严禁**使用 Options API（除非维护 Vue 2 遗留代码）；
- **严禁**使用 `<script setup>` 不带 lang="ts"（裸 JS 不加类型）；
- defineProps / defineEmits 必须使用泛型类型声明，禁止 runtime 字符串声明。

### 🚨 铁律二：TypeScript 类型安全铁律
- 严禁使用 `any` 类型；用 `unknown` + 类型守卫替代；
- 严禁使用 `@ts-ignore`；优先修复类型而非压制报错；
- 组件 Props 必须定义显式 interface，禁止内联匿名对象类型重复定义；
- API 响应必须定义强类型接口，禁止裸 `as any` 断言绕过类型检查。

### 🚨 铁律三：Composable 命名与封装规范
- 所有 Composable 必须以 `use` 前缀命名（`useAuth`、`useUserList`、`useLocalStorage`）；
- 每个 Composable 单一职责，禁止一个 Composable 包揽多个无关逻辑；
- Composable 中使用 `onUnmounted` 清理副作用（EventListener、Timer、AbortController）；
- **严禁**使用 Mixin，用 Composable 替代一切 Mixin 场景。

### 🚨 铁律四：响应式陷阱防范
- 解构 reactive 对象会丢失响应性，必须用 `toRefs()` 解构：
  ```typescript
  // ❌ 禁止：丢失响应性
  const { name, age } = userStore;
  // ✅ 推荐：保留响应性
  const { name, age } = storeToRefs(userStore);
  ```
- 从 `defineProps` 解构时同样需要 `toRefs(props)` 或直接访问 `props.xxx`；
- 严禁将 `reactive()` 对象整体替换（会丢失响应性），应修改其属性；
- 异步函数中访问响应式数据，注意 `await` 后 `getCurrentInstance()` 为 null。

### 🚨 铁律五：事件处理器命名约定
- 所有事件处理函数必须以 `handle` 前缀命名（`handleClick`、`handleSubmit`、`handleScroll`）；
- Emit 事件名使用 kebab-case（`update:model-value`），Props 使用 camelCase；
- 函数单一职责：超过 **30 行** 的函数强制拆分。

### 🚨 铁律六：组件命名规范
- SFC 文件名和组件名必须使用 **PascalCase**（`UserProfile.vue`、`NavBar.vue`）；
- 应用级单例组件以 `The` 前缀命名（`TheHeader.vue`、`TheSidebar.vue`）；
- 基础 UI 原子组件以 `Base` 前缀命名（`BaseButton.vue`、`BaseInput.vue`）；
- 禁止单词组件名（`Header.vue` ❌ → `TheHeader.vue` ✅）。

---

# 2. 项目目录结构规范 (Project Architecture)

### 2.1 Nuxt 3 标准结构

```
├── app.vue                       # 根组件
├── nuxt.config.ts                # Nuxt 配置
├── app.config.ts                 # 运行时应用配置（主题色/功能开关）
├── pages/                        # 文件系统路由
│   ├── index.vue
│   ├── about.vue
│   └── user/
│       ├── [id].vue              # 动态路由
│       └── index.vue
├── components/                   # 组件（自动导入）
│   ├── Base/                     # 原子 UI 组件
│   │   ├── BaseButton.vue
│   │   └── BaseInput.vue
│   └── features/                 # 业务功能组件
│       └── auth/
│           └── LoginForm.vue
├── composables/                  # Composable（自动导入）
│   ├── useAuth.ts
│   └── useUserList.ts
├── stores/                       # Pinia Store（自动导入）
│   ├── user.ts
│   └── cart.ts
├── server/                       # Nitro 服务端
│   ├── api/                      # API 路由
│   │   └── users/
│   │       └── index.get.ts
│   └── middleware/
├── middleware/                   # 路由中间件
│   └── auth.ts
├── plugins/                      # 插件（客户端/服务端）
├── utils/                        # 工具函数（自动导入）
│   ├── format.ts
│   └── validate.ts
└── types/                        # 全局类型定义
    └── index.d.ts
```

### 2.2 Vite + Vue 3 SPA 标准结构

```
src/
├── main.ts                       # 入口
├── App.vue                       # 根组件
├── router/
│   └── index.ts                  # Vue Router 4
├── stores/                       # Pinia Store
├── components/
│   ├── base/                     # 原子组件
│   └── features/                 # 功能组件
├── composables/                  # Composable
├── views/                        # 页面级组件（路由对应）
├── utils/
├── types/
└── assets/
```

---

# 3. 组件规范 (Component Patterns)

### 3.1 标准 SFC 模板

```vue
<!-- components/features/user/UserProfile.vue -->
<script setup lang="ts">
import { computed } from 'vue'
import { storeToRefs } from 'pinia'
import { useUserStore } from '@/stores/user'

// ✅ 接口定义在文件顶部
interface Props {
  userId: string
  showAvatar?: boolean
}

// ✅ withDefaults 设置默认值
const props = withDefaults(defineProps<Props>(), {
  showAvatar: true,
})

// ✅ Emit 类型声明
const emit = defineEmits<{
  updated: [user: User]
  deleted: [userId: string]
}>()

const userStore = useUserStore()
// ✅ storeToRefs 保留响应性
const { currentUser, isLoading } = storeToRefs(userStore)

// ✅ 计算属性
const displayName = computed(() =>
  currentUser.value ? `${currentUser.value.name}` : '未知用户'
)

// ✅ handle 前缀事件处理器
async function handleDelete() {
  await userStore.deleteUser(props.userId)
  emit('deleted', props.userId)
}
</script>

<template>
  <!-- ✅ 单根元素（或 Fragment） -->
  <div class="user-profile">
    <img v-if="showAvatar" :src="currentUser?.avatarUrl" :alt="displayName">
    <h2>{{ displayName }}</h2>
    <button :disabled="isLoading" @click="handleDelete">删除</button>
  </div>
</template>
```

### 3.2 Composable 标准模板

```typescript
// composables/useUserList.ts
import { ref, computed, onUnmounted } from 'vue'

interface User {
  id: string
  name: string
  email: string
}

// ✅ use 前缀 + 明确返回类型
export function useUserList(options?: { pageSize?: number }) {
  const { pageSize = 20 } = options ?? {}

  const users = ref<User[]>([])
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const page = ref(1)

  // ✅ AbortController 防止组件销毁后的请求污染
  let abortController: AbortController | null = null

  const totalPages = computed(() => Math.ceil(users.value.length / pageSize))

  async function fetchUsers() {
    abortController?.abort()
    abortController = new AbortController()

    isLoading.value = true
    error.value = null

    try {
      const res = await fetch(`/api/users?page=${page.value}`, {
        signal: abortController.signal,
      })
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      users.value = await res.json()
    } catch (err) {
      if (err instanceof Error && err.name === 'AbortError') return
      error.value = err instanceof Error ? err.message : '请求失败'
    } finally {
      isLoading.value = false
    }
  }

  // ✅ 清理副作用
  onUnmounted(() => {
    abortController?.abort()
  })

  return {
    users: readonly(users), // ✅ 暴露只读引用，防止外部意外修改
    isLoading: readonly(isLoading),
    error: readonly(error),
    page,
    totalPages,
    fetchUsers,
  }
}
```

---

# 4. Pinia Store 规范 (Pinia Patterns)

### 4.1 Setup Store（推荐，禁止 Option Store）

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

// ✅ 推荐：Setup Store 语法（与 Composition API 一致）
export const useUserStore = defineStore('user', () => {
  // ref() → state
  const currentUser = ref<User | null>(null)
  const isLoading = ref(false)

  // computed() → getters
  const isLoggedIn = computed(() => currentUser.value !== null)
  const displayName = computed(() => currentUser.value?.name ?? '游客')

  // function → actions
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

// ❌ 禁止：Option Store（冗余样板，与 Composition API 割裂）
// export const useUserStore = defineStore('user', {
//   state: () => ({ user: null }),
//   getters: { ... },
//   actions: { ... },
// })
```

### 4.2 Store 最佳实践

```typescript
// ✅ 组件中正确使用 Store
<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

// ✅ storeToRefs 解构响应式数据（保留响应性）
const { currentUser, isLoading, isLoggedIn } = storeToRefs(userStore)

// ✅ 直接解构 actions（函数无需 storeToRefs）
const { login, logout } = userStore
</script>
```

---

# 5. Nuxt 3 数据获取规范 (Data Fetching)

```typescript
// ✅ pages/user/[id].vue - useFetch（SSR 友好，自动去重）
<script setup lang="ts">
const route = useRoute()

const { data: user, pending, error, refresh } = await useFetch<User>(
  () => `/api/users/${route.params.id}`,
  {
    // 缓存策略
    getCachedData: (key) => useNuxtApp().payload.data[key], // payload 复用
    // 请求选项
    headers: useRequestHeaders(['cookie']), // SSR 传递 Cookie
  }
)

// ✅ 动态路由参数变化时自动刷新
watch(() => route.params.id, refresh)
</script>

// ✅ server/api/users/[id].get.ts - Nitro API 路由
export default defineEventHandler(async (event) => {
  const id = getRouterParam(event, 'id')
  if (!id) throw createError({ statusCode: 400, message: 'id 必填' })

  const user = await db.user.findUnique({ where: { id } })
  if (!user) throw createError({ statusCode: 404, message: '用户不存在' })

  return user
})
```

---

# 6. 性能优化规范 (Performance)

### 6.1 组件懒加载

```typescript
// ✅ Nuxt 3：自动懒加载（LazyXxx 前缀）
<template>
  <LazyUserProfile v-if="showProfile" :user-id="userId" />
</template>

// ✅ Vite：defineAsyncComponent
import { defineAsyncComponent } from 'vue'
const HeavyChart = defineAsyncComponent({
  loader: () => import('@/components/features/Chart.vue'),
  loadingComponent: LoadingSpinner,
  delay: 200,
  errorComponent: ErrorDisplay,
})
```

### 6.2 v-for 与 key 规范

```vue
<!-- ✅ 推荐：稳定唯一 ID 作为 key -->
<li v-for="item in list" :key="item.id">{{ item.name }}</li>

<!-- ❌ 禁止：index 作为 key（数据增删时 Diff 失效） -->
<li v-for="(item, index) in list" :key="index">{{ item.name }}</li>
```

### 6.3 计算属性 vs 方法

```typescript
// ✅ 推荐：computed 缓存（依赖不变时不重算）
const expensiveResult = computed(() => heavyCalculation(data.value))

// ❌ 禁止：在 template 中调用方法（每次渲染都执行）
// <template>{{ heavyCalculation(data) }}</template>
```

---

# 7. Vue Router 4 规范 (Routing)

```typescript
// router/index.ts
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/HomeView.vue'), // ✅ 懒加载
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('@/views/DashboardView.vue'),
      meta: { requiresAuth: true }, // ✅ 路由元信息
    },
  ],
  scrollBehavior: (to, from, savedPosition) => savedPosition ?? { top: 0 },
})

// ✅ 全局导航守卫（鉴权）
router.beforeEach((to) => {
  const userStore = useUserStore()
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
})
```

---

# 8. 状态管理选型矩阵 (State Management)

| 场景 | 推荐方案 | 说明 |
| :--- | :--- | :--- |
| **组件局部状态** | `ref` / `reactive` | 单组件内，无需跨层 |
| **跨组件共享（轻量）** | `provide/inject` + Composable | ≤3 层嵌套 |
| **应用级全局状态** | **Pinia Setup Store** | 主推，替代 Vuex |
| **服务器状态/缓存** | `useFetch` / `useAsyncData` (Nuxt) | 自动 SSR 去重与缓存 |
| **表单状态** | **VeeValidate** + Zod / Yup | 类型安全表单校验 |

---

# 9. 排障武器库 (Troubleshooting)

| 症状 | 根因 | 解决方案 |
| :--- | :--- | :--- |
| 解构 Store 数据丢失响应性 | 未用 storeToRefs | `const { x } = storeToRefs(store)` |
| 解构 reactive 丢失响应性 | 直接解构 | `const { x } = toRefs(state)` |
| `[Vue warn]: Missing required prop` | 父组件未传必填 prop | 检查 Props 接口定义与调用处 |
| Hydration mismatch（Nuxt） | SSR/CSR 渲染结果不一致 | 检查 `Date.now()` / 浏览器 API；用 `<ClientOnly>` 包裹 |
| v-for 列表更新异常 | 使用 index 作为 key | 改用稳定唯一 ID |
| Pinia state 持久化失效 | 未使用 persist 插件 | 安装 `pinia-plugin-persistedstate` |
| `getCurrentInstance()` 返回 null | 在 await 后调用 | 在 await 前保存 instance 引用 |
| useRoute 在 setup 外报错 | 在非 setup 上下文调用 | 封装进 Composable 或传参 |
| 路由跳转后 Composable 状态残留 | onUnmounted 未清理 | 添加清理逻辑（abort/clearInterval） |

---

# 10. 现代版本适配基线 (Version Baseline)

| 技术 | 推荐版本 | 关键特性 |
| :--- | :--- | :--- |
| Vue | 3.4+ | `defineModel`、`v-bind` 同名简写、编译器宏增强 |
| Nuxt | 3.12+ | Nuxt DevTools、Server Components、Layers |
| Pinia | 2.x | Setup Store、Plugin API |
| Vue Router | 4.x | Composition API、`useRoute`/`useRouter` |
| Vite | 5.x | 极速 HMR、环境变量类型安全 |
| TypeScript | 5.x | 装饰器标准化 |
| Node.js | 20 LTS+ | Nuxt 3 最低要求 |

> **存量项目适配**：优先检查 `package.json` 中的 vue/nuxt 版本；
> Vue 2 → Vue 3 迁移禁止直接替换 Options API，必须分模块渐进式迁移。
