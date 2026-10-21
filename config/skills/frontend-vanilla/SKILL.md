---
name: frontend-vanilla
description: >-
  HTML5/CSS3/Vanilla JavaScript 现代前端静态页面工程规范技能。
  当任务涉及纯静态页面、Landing Page、管理后台原型、H5 营销页或无框架前端工程时自动激活。
  涵盖语义化 HTML5 结构规范、现代 CSS 设计系统（变量/Flexbox/Grid/动效）、ES6+ 模块化编程范式、
  SEO 最佳实践、WCAG 无障碍基线、性能优化铁律与调试排障武器库。
---

# HTML5 / CSS3 / Vanilla JS 现代前端工程规范 (Frontend Vanilla Skill)

本技能定义了在**纯静态页面、Landing Page、H5 营销推广页与轻量原型开发**时的工程质量基线、视觉设计系统与渐进式手册索引。

---

## 1. 核心铁律与绝对红线 (Core Redlines)

1. 🚨 **语义优先与结构样式解耦**：
   - 严禁在 HTML 结构中直接书写内联 `style="..."`（除 JS 动态计算平滑过渡属性外）；
   - 严禁全篇 `<div>` 套娃，页面骨架必须使用 `header` / `main` / `nav` / `section` / `footer`；
   - 页面有且仅有一个 `<h1>`，且标题层级（`h1 -> h2 -> h3`）必须严格连续，严禁跨级跳跃。
2. 🚨 **CSS 变量系统先行 (Design Tokens First)**：
   - 所有色彩、间距网格、圆角与阴影必须统一在 `:root` 中声明为 CSS 自定义属性；
   - 微动效必须限定于 `transform` 与 `opacity`（GPU 硬件合成层），严禁触发 Reflow 回流重排；
   - 必须通过 `@media (prefers-reduced-motion: reduce)` 提供减弱动效降级保障。
3. 🚨 **现代 ES6+ 与防御性 DOM 操作**：
   - 彻底废除 `var`，一律使用 `const` / `let`；强制使用严格全等 `===`；
   - 脚本必须使用 `<script type="module">` 载入，严禁污染 `window` 全局命名空间；
   - 严禁使用 `window.scroll` 高频轮询，视口曝光与懒加载统一采用 `IntersectionObserver`。
4. 🚨 **性能、SEO 与防重提交门禁**：
   - 所有 `<img>` 标签必须显式配置 `width`、`height` 属性（杜绝 CLS 布局抖动）与 `alt` 文本；
   - 页面必须完整配置 SEO 三件套（`title`、`meta[description]` ≤155 字符、OG 标签）；
   - 表单提交必须在异步请求返回前立即锁定提交按钮，杜绝重复写入。

---

## 2. 标准开发工作流 (Standard Workflow)

1. **结构搭建**：按语义化地标编写纯粹的 HTML5 文档结构与 SEO Meta 标签；
2. **样式注入**：在 `styles/tokens.css` 中确立 CSS 变量，再编写组件类名样式；
3. **交互编排**：编写 ES6 模块化 JS，通过 `IntersectionObserver` 挂载动效，通过 `FormData` 异步提交；
4. **性能验证**：检查 CLS < 0.1、LCP < 2.5s 及无内联样式污染。

---

## 3. 渐进式专业参考手册 (Progressive Disclosure References)

根据具体涉及的业务场景，**按需查阅 `references/` 目录下的专门规约**，严禁将全量子文档一次性无脑全部展开：

| 场景模块 | 参考子文档 | 核心涵盖规范 |
| :--- | :--- | :--- |
| **HTML 语义与 SEO** | [01_html_semantics_and_seo.md](references/01_html_semantics_and_seo.md) | • HTML5 标准语义化骨架模版<br>• 唯一 H1 门禁与标题层级递减<br>• SEO 三件套与图片防 CLS 尺寸规范 |
| **CSS 设计系统与微动效** | [02_css_design_system_and_animation.md](references/02_css_design_system_and_animation.md) | • CSS 变量 Design Tokens 设计系统<br>• GPU 加速微动效与 prefers-reduced-motion 降级<br>• 生产级 CSS 模块化物理组织目录 |
| **现代 JS 与 DOM 交互** | [03_modern_javascript_and_dom.md](references/03_modern_javascript_and_dom.md) | • DOM 工具函数标准化封装 (`$` / `$$` / `on`)<br>• IntersectionObserver 视口懒加载动效<br>• 防重复提交与 FormData 异步交互范式 |
| **无障碍基线与排障武器库** | [04_accessibility_and_performance.md](references/04_accessibility_and_performance.md) | • WCAG AA 级色彩对比度与全键盘导航基线<br>• LCP、CLS 与字体 FOIT 白屏优化<br>• 滚动卡顿、300ms 延迟等经典排障表 |
