# Vue 3 性能优化与排障武器库 (Performance & Troubleshooting)

## 1. 关键性能优化准则

### 1.1 异步懒加载组件
- **Nuxt 3**：使用内置 `Lazy` 前缀自动启用异步按需加载：
  ```html
  <LazyUserProfile v-if="showProfile" :user-id="userId" />
  ```
- **Vite SPA**：使用 `defineAsyncComponent` 并提供降级占位：
  ```typescript
  import { defineAsyncComponent } from 'vue'
  const HeavyChart = defineAsyncComponent({
    loader: () => import('@/components/features/Chart.vue'),
    loadingComponent: LoadingSpinner,
    delay: 200,
  })
  ```

### 1.2 稳定唯一 Key 原则
- **严禁** 在可变动态列表中使用 `index` 作为 `:key`，必须绑定数据本身的业务唯一主键（如 `item.id`），杜绝 DOM 复用错乱。

### 1.3 Computed 派生缓存 vs 模板函数调用
- 复杂数据过滤与转换一律通过 `computed` 封装利用响应式依赖缓存；
- **严禁** 在 Template 中直接调用长耗时函数计算，避免每次重绘都触发昂贵重算。

---

## 2. 经典排障速查表 (Troubleshooting Matrix)

| 异常现象 | 核心根因 (RCA) | 解决方案 |
| :--- | :--- | :--- |
| **解构 Store 属性后变更不触发视图更新** | 直接使用了 ES6 解构，丢弃了 Proxy 拦截 | 改用 `const { val } = storeToRefs(store)` |
| **解构 reactive 对象后响应性丢失** | 直接解构断开了属性与根对象的关联 | 使用 `toRefs(state)` 后再解构，或直接访问 `state.val` |
| **Hydration mismatch 警告 (Nuxt 3)** | 客户端与服务端初始 HTML 树不一致（如使用 `Date.now()`、`window`、`localStorage`） | 提取到 `onMounted` 之后，或使用 `<ClientOnly>` 组件包裹 |
| **`getCurrentInstance()` 返回 null** | 在异步 `await` 之后调用导致上下文丢失 | 必须在顶层或 `await` 之前保存实例引用 |
| **页面跳转后旧定时器仍持续报错** | 组件销毁时未释放副作用 | 在 `onUnmounted` 中调用 `clearInterval` 或 `abortController.abort()` |
| **`[Vue warn]: Missing required prop`** | 父组件传递了 undefined 或字段名大小写不符 | 检查 TS Props interface 定义，Props 使用 camelCase 并在模板用 kebab-case |
