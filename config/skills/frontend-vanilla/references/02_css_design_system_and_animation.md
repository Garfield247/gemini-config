# CSS 设计系统与微动效规范 (CSS Design Tokens & Motion)

## 1. CSS 变量设计系统 (Design Tokens)

```css
:root {
  /* 色彩系统（推荐 HSL，便于计算悬停亮度明暗） */
  --color-primary: hsl(220, 85%, 56%);
  --color-primary-hover: hsl(220, 85%, 48%);
  --color-bg: #0f172a;
  --color-surface: #1e293b;
  --color-text-main: #f8fafc;
  --color-text-muted: #94a3b8;
  --color-border: #334155;

  /* 8px 网格基准间距 */
  --space-1: 0.25rem; /* 4px */
  --space-2: 0.5rem;  /* 8px */
  --space-3: 0.75rem; /* 12px */
  --space-4: 1rem;    /* 16px */
  --space-6: 1.5rem;  /* 24px */
  --space-8: 2rem;    /* 32px */

  /* 现代无衬线字体栈 */
  --font-sans: 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  
  /* 动效过渡 */
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  --duration-fast: 150ms;
  --duration-base: 250ms;

  /* 阴影与微光 */
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.2);
  --shadow-glow: 0 0 20px rgba(99, 102, 241, 0.25);
}
```

---

## 2. GPU 硬件加速微动效与无障碍降级

```css
/* ✅ 推荐：仅针对 transform 和 opacity 施发动效（触发 GPU 合成层，不引发 Reflow） */
.interactive-card {
  transition: transform var(--duration-base) var(--ease-out),
              box-shadow var(--duration-base) var(--ease-out);
  will-change: transform;
}

.interactive-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-glow);
}

/* 🚨 严守无障碍偏好：用户启用减弱动效时，将动画时长压制至最小 */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

---

## 3. 生产级 CSS 文件物理组织

```text
styles/
├── tokens.css        # 全局 CSS 变量 (:root)
├── reset.css         # 消除跨浏览器差异的现代 Reset
├── typography.css    # 文本与排版系统
├── layout.css        # 容器、Flexbox / Grid 工具类
├── components/       # 独立 UI 模块 (button.css, card.css, dialog.css)
└── main.css          # 总览打包入口 (@import 汇总)
```
