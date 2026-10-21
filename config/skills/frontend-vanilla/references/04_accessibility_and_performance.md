# 无障碍基线、性能基准与排障武器库 (Accessibility & Troubleshooting)

## 1. WCAG AA 级无障碍访问基线

1. **色彩对比度要求**：常规正文与背景色的对比度必须达到至少 **4.5:1**；大字号文本（≥18pt 或 ≥14pt 粗体）至少达到 **3:1**；
2. **全键盘可导航性**：
   - 凡可点击交互的自定义元素（如 `<div role="button">`），必须显式补齐 `tabindex="0"`，并监听 `keydown` 响应 Enter / Space 按键；
   - 纯图标按钮必须通过 `aria-label` 提供文字等效说明，内部 SVG 需标注 `aria-hidden="true"`。

```html
<!-- ✅ 满足 WCAG AA 的键盘可操作按钮 -->
<button type="button" aria-label="关闭当前浮层" class="close-btn">
  <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24">
    <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" stroke-width="2"/>
  </svg>
</button>
```

---

## 2. 网页性能关键红线

| 性能指标 | 达标红线 | 核心保障手段 |
| :--- | :--- | :--- |
| **LCP (最大内容绘制)** | `< 2.5s` | 首屏英雄大图使用 `fetchpriority="high"` + `loading="eager"`，图片转为 WebP/AVIF |
| **CLS (累积布局偏移)** | `< 0.1` | 所有图片、视频、iframe 必须预置 `width` 与 `height` 属性 |
| **FID/INP (交互响应延迟)** | `< 200ms` | 脚本统一添加 `type="module"` 异步非阻塞载入，避免主线程长任务阻塞 |
| **字体加载 (FOIT)** | 零文字白屏闪烁 | 外部字体统一声明 `font-display: swap` 并配合 `preconnect` 提前握手 |

---

## 3. 经典故障速查矩阵 (Troubleshooting Matrix)

| 症状现象 | 根本机理 (RCA) | 修复方案 |
| :--- | :--- | :--- |
| **页面文字闪现白屏（FOIT）** | 自定义字体在网络拉取期间隐藏了备用文字 | 在 `@font-face` 中显式指定 `font-display: swap;` |
| **移动端滚动极为卡顿** | 监听了 `window.onscroll` 且高频触发重绘 | 彻底下线 scroll 监听，全面替换为 `IntersectionObserver` |
| **移动端按钮轻触有 300ms 迟滞** | 浏览器默认等待双击缩放判断 | 为交互元素或全局设置 `touch-action: manipulation;` |
| **表单多次重复触发提交** | 异步请求返回前未将提交控件置灰 | 在触发第一行立即置 `submitBtn.disabled = true` |
