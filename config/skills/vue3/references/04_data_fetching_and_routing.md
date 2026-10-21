# Nuxt 3 数据获取与 Vue Router 4 导航契约 (Data Fetching & Routing)

## 1. Nuxt 3 数据获取最佳实践 (`useFetch`)

```vue
<!-- pages/user/[id].vue -->
<script setup lang="ts">
interface User {
  id: string
  name: string
  email: string
}

const route = useRoute()

// ✅ useFetch：服务端渲染时直接拉取，客户端复用 payload，避免重复请求
const { data: user, pending, error, refresh } = await useFetch<User>(
  () => `/api/users/${route.params.id}`,
  {
    // 复用已缓存数据
    getCachedData: (key) => useNuxtApp().payload.data[key],
    // SSR 下透传 Cookie 保证鉴权生效
    headers: useRequestHeaders(['cookie']),
  }
)

// ✅ 动态路由参数变更自动重新拉取
watch(() => route.params.id, () => refresh())
</script>

<template>
  <div v-if="pending">加载中...</div>
  <div v-else-if="error">错误：{{ error.message }}</div>
  <div v-else-if="user">
    <h1>{{ user.name }}</h1>
    <p>{{ user.email }}</p>
  </div>
</template>
```

---

## 2. Nitro 服务端路由规范 (`server/api/`)

```typescript
// server/api/users/[id].get.ts
export default defineEventHandler(async (event) => {
  const id = getRouterParam(event, 'id')
  if (!id) {
    throw createError({ statusCode: 400, statusMessage: '缺少必填路径参数 id' })
  }

  const user = await db.user.findUnique({ where: { id } })
  if (!user) {
    throw createError({ statusCode: 404, statusMessage: '目标用户不存在' })
  }

  return user
})
```

---

## 3. Vue Router 4 路由元信息与全局导航守卫

```typescript
// router/index.ts
import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/HomeView.vue'), // 路由懒加载
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('@/views/DashboardView.vue'),
      meta: { requiresAuth: true },                   // 显式元信息声明
    },
  ],
  scrollBehavior: (to, from, savedPosition) => savedPosition ?? { top: 0 },
})

// 全局路由鉴权守卫
router.beforeEach((to) => {
  const userStore = useUserStore()
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
})

export default router
```
