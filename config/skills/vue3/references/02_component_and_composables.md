# SFC 组件模式与 Composable 封装范式 (Component & Composable Patterns)

## 1. 标准 SFC 模板与 Props / Emits 规范

```vue
<!-- components/features/user/UserProfile.vue -->
<script setup lang="ts">
import { computed } from 'vue'
import { storeToRefs } from 'pinia'
import { useUserStore } from '@/stores/user'

// ✅ 1. Props 显式 interface 定义在顶部
interface Props {
  userId: string
  showAvatar?: boolean
}

// ✅ 2. withDefaults 设置默认值
const props = withDefaults(defineProps<Props>(), {
  showAvatar: true,
})

// ✅ 3. Emit 泛型元组类型声明
const emit = defineEmits<{
  updated: [user: User]
  deleted: [userId: string]
}>()

const userStore = useUserStore()
// ✅ 4. storeToRefs 保留响应性解构
const { currentUser, isLoading } = storeToRefs(userStore)

// ✅ 5. computed 响应式派生
const displayName = computed(() =>
  currentUser.value ? `${currentUser.value.name}` : '未知用户'
)

// ✅ 6. handle 前缀事件处理器
async function handleDelete() {
  await userStore.deleteUser(props.userId)
  emit('deleted', props.userId)
}
</script>

<template>
  <div class="user-profile">
    <img v-if="showAvatar" :src="currentUser?.avatarUrl" :alt="displayName">
    <h2>{{ displayName }}</h2>
    <button :disabled="isLoading" @click="handleDelete">删除</button>
  </div>
</template>
```

---

## 2. Composable 标准封装与生命周期副作用清理

```typescript
// composables/useUserList.ts
import { ref, computed, onUnmounted, readonly } from 'vue'

interface User {
  id: string
  name: string
  email: string
}

// ✅ use 前缀命名 + 明确类型入参与出参
export function useUserList(options?: { pageSize?: number }) {
  const { pageSize = 20 } = options ?? {}

  const users = ref<User[]>([])
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const page = ref(1)

  // ✅ AbortController 防止组件卸载后的请求竞态与内存泄漏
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

  // ✅ 组件卸载时严格回收定时器与 HTTP 请求
  onUnmounted(() => {
    abortController?.abort()
  })

  return {
    users: readonly(users),       // 仅对外暴露只读状态，防止外部直接脏修改
    isLoading: readonly(isLoading),
    error: readonly(error),
    page,
    totalPages,
    fetchUsers,
  }
}
```
