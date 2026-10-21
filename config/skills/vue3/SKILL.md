---
name: vue3
description: >-
  Vue 3 Composition API + Nuxt 3 + Pinia 现代前端工程规范技能。
  当任务涉及 Vue 3 组件开发、Nuxt 3 全栈应用、Pinia 状态管理或 Vue 生态 TypeScript 架构时自动激活。
  涵盖 script setup 强制规范、Composition API 与 Composable 封装铁律、TypeScript 类型安全、
  Pinia Setup Store 标准、Nuxt 3 目录架构与性能优化、响应式陷阱防范与排障武器库。
---

# Vue 3 / Nuxt 3 / Pinia 现代前端工程规范 (Vue 3 Skill)

本技能定义了基于 **Vue 3 (Composition API)、Nuxt 3 全栈框架及 Pinia 状态管理** 开发、重构或审查现代前端应用时的架构准则、质量红线与渐进式手册索引。

---

## 1. 核心铁律与绝对红线 (Core Redlines)

1. 🚨 **强制使用 `<script setup lang="ts">`**：
   - 所有 SFC 组件必须声明 `lang="ts"`；
   - **坚决禁止使用 Options API**（维护旧 Vue 2 遗留工程除外）；
   - `defineProps` / `defineEmits` 必须使用 TypeScript 泛型声明，禁止运行时纯字符串数组定义。
2. 🚨 **TypeScript 类型安全红线**：
   - 坚决杜绝 `any` 与 `@ts-ignore`；未知类型使用 `unknown` + 类型守卫；
   - 组件 Props 必须使用显式 `interface` 定义，禁止内联匿名对象；API 响应必须声明强类型。
3. 🚨 **Composable 封装与生命周期副作用清理**：
   - Composable 统一以 `use` 为前缀，保持单一职责；
   - 凡涉及 `addEventListener`、定时器、轮询或网络请求，**必须在 `onUnmounted` 中调用清理或 AbortController 取消**，严禁内存泄漏与竞态写入。
4. 🚨 **响应式陷阱防范**：
   - 解构 Store 属性必须使用 `storeToRefs(store)`，解构 `reactive` 必须使用 `toRefs()`；
   - 严禁对 `reactive` 对象进行整体重新赋值（破坏 Proxy 引用）；
   - 在异步函数中访问组件上下文，必须在 `await` 之前保存实例引用（防止 `getCurrentInstance()` 丢失）。
5. 🚨 **规范命名与单根约束**：
   - SFC 文件名和组件名必须使用 **PascalCase**（如 `UserProfile.vue`），基础 UI 组件以 `Base` 开头（如 `BaseButton.vue`），单例组件以 `The` 开头；
   - 事件处理函数统一以 `handle` 为前缀（如 `handleClick`、`handleSubmit`）；单一函数超过 **30 行** 强制拆分。

---

## 2. 标准开发工作流 (Standard Workflow)

1. **类型先行**：在 `types/` 或组件顶部先定义 Props / Emit / Model 强类型契约；
2. **逻辑内聚**：复杂状态与异步交互提取至独立 `composables/useXxx.ts` 并落实 `onUnmounted` 清理；
3. **全局状态**：多组件共享状态统一接入 `stores/` 中的 Pinia Setup Store；
4. **组件装配**：SFC 聚焦于 UI 视图绑定与事件调度；
5. **验证交付**：运行 `npm run type-check` 或 `vue-tsc --noEmit`，确保零类型错误。

---

## 3. 渐进式专业参考手册 (Progressive Disclosure References)

根据具体涉及的业务场景，**按需查阅 `references/` 目录下的专门规约**，严禁将全量子文档一次性无脑全部展开：

| 场景模块 | 参考子文档 | 核心涵盖规范 |
| :--- | :--- | :--- |
| **工程拓扑与版本基线** | [01_project_structure.md](references/01_project_structure.md) | • Nuxt 3 全栈工程目录拓扑<br>• Vite + Vue 3 SPA 规范结构<br>• Vue 3.4+ / Nuxt 3.12+ / Node 20 LTS 版本适配基线 |
| **组件设计与逻辑复用** | [02_component_and_composables.md](references/02_component_and_composables.md) | • 标准 SFC 模板与 Props / Emits 泛型定义<br>• Composable 封装模式与只读暴露 (`readonly`)<br>• AbortController 网络中断与副作用回收 |
| **全局状态管理** | [03_pinia_and_state.md](references/03_pinia_and_state.md) | • Pinia Setup Store 标准范式（禁 Option Store）<br>• `storeToRefs` 响应式解构军规<br>• 状态管理分级选型矩阵（局部/透传/全局/服务端缓存） |
| **数据拉取与路由机制** | [04_data_fetching_and_routing.md](references/04_data_fetching_and_routing.md) | • Nuxt 3 `useFetch` 服务端渲染与 Payload 复用<br>• Nitro `server/api/` 服务端路由定义<br>• Vue Router 4 懒加载与全局鉴权路由守卫 |
| **性能优化与排障武器库** | [05_performance_and_troubleshooting.md](references/05_performance_and_troubleshooting.md) | • 异步懒加载与 computed 派生缓存<br>• v-for 稳定唯一 Key 原则<br>• 响应式解构失效、水合不匹配 (Hydration mismatch) 等经典排障表 |
