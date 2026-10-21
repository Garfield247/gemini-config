# Nuxt 3 与 Vite + Vue 3 目录拓扑与版本基线 (Project Structure & Versions)

## 1. Nuxt 3 标准全栈工程目录

```text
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

---

## 2. Vite + Vue 3 SPA 标准工程结构

```text
src/
├── main.ts                       # 应用入口
├── App.vue                       # 根组件
├── router/
│   └── index.ts                  # Vue Router 4 配置
├── stores/                       # Pinia Store 集中区
├── components/
│   ├── base/                     # 通用原子组件
│   └── features/                 # 业务模块组件
├── composables/                  # 业务 Composable 逻辑复用
├── views/                        # 页面级组件（路由一一对应）
├── utils/                        # 纯辅助函数
├── types/                        # TypeScript 类型声明
└── assets/                       # 静态资源与样式
```

---

## 3. 现代版本适配基线 (Version Baseline)

| 技术 | 推荐基线 | 关键特性与注意事项 |
| :--- | :--- | :--- |
| **Vue** | 3.4+ | `defineModel` 双向绑定简化、`v-bind` 同名简写、编译器宏性能提升 |
| **Nuxt** | 3.12+ | Nuxt DevTools、Server Components、Layers 多层扩展 |
| **Pinia** | 2.x | Setup Store 范式、Plugin 插件机制 |
| **Vue Router** | 4.x | Composition API 深度整合、`useRoute` / `useRouter` |
| **Vite** | 5.x | Rollup 4 内核、极速 HMR、环境变量类型安全 |
| **TypeScript** | 5.x | 标准化装饰器、类型推断性能优化 |
| **Node.js** | 20 LTS+ | Nuxt 3 与 modern Vite 最低稳定运行要求 |

> **存量项目适配铁律**：进入工程前第一步检查 `package.json` 中的 vue/nuxt 版本；Vue 2 到 Vue 3 迁移禁止一刀切，必须按模块渐进式解耦重构。
