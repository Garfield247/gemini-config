# HTML5 语义化架构与 SEO 规范 (HTML Semantics & SEO)

## 1. HTML5 标准骨架模板

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  
  <!-- SEO 核心三件套 -->
  <title>页面标题 | 站点全名</title>
  <meta name="description" content="精准凝练的页面摘要，建议控制在 155 个字符以内">
  <meta property="og:title" content="社交分享标题">
  <meta property="og:description" content="社交分享内容摘要">
  <meta property="og:type" content="website">

  <!-- 性能预连接与样式载入 -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="/styles/main.css">
</head>
<body>
  <!-- 语义化地标 -->
  <header role="banner">
    <nav aria-label="主导航">...</nav>
  </header>

  <main id="main-content">
    <!-- 🚨 页面有且仅有一个 H1 -->
    <h1>核心主标题</h1>
    <section>
      <h2>二级分组标题</h2>
    </section>
  </main>

  <footer role="contentinfo">
    <p>&copy; 2026 站点版权所有</p>
  </footer>

  <script type="module" src="/scripts/main.js"></script>
</body>
</html>
```

---

## 2. 标题层级与图片排版铁律

1. **唯一 H1 门禁**：每个物理 HTML 页面**有且仅能包含一个 `<h1>` 标签**，且层级必须严格连续递减（`h1 -> h2 -> h3`），严禁跨级跳跃；
2. **严禁以样式为目的使用标题**：视觉上的文本字号加粗不得滥用 `<h3>`/`<h4>`，必须使用 CSS 类或 `<strong>`；
3. **消除 CLS 布局抖动**：
   - 所有 `<img>` 标签**必须显式声明 `width` 与 `height` 属性**；
   - 必须配置具有明确语义的 `alt` 描述文本；
   - 默认启用 `loading="lazy"` 与 `decoding="async"`（除首屏 LCP 英雄图外）。
