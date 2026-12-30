# 弹窗定高稳态、抽屉选型与唯一滚动域规范 (Modal & Scroll Lock)

## 1. 🚨 弹窗尺寸不跳动与宽高分级矩阵

- **定高稳态铁律**：任何承载异步列表、表格、分页或 Tab 切换的弹窗，**必须固定主体高度**（如 `h-[min(680px,85vh)]`），确保加载 Skeleton、空状态（Empty）、1 条数据与满页 20 条数据之间外框高度纹丝不动，杜绝确认按钮上下跳跃导致误点击。
- **按内容宽度选型容器（严禁窄弹窗硬塞宽表产生横向滚动）**：

| 内容形态 | 推荐容器规格 | 禁止反模式 |
| :--- | :--- | :--- |
| **简单确认 / 单列小表单**（≤ 5 字段） | 中窄弹窗 `w-[480px]` ~ `w-[560px]` | ❌ 不设 `max-w-[92vw]` 导致小屏撑破视区 |
| **列表选择 / 常规多栏表单** | 宽弹窗 `w-[720px]` ~ `w-[840px]` | ❌ 用默认 `520px` 弹窗硬塞筛选栏+4列以上表格 |
| **多列数据表 / 复杂配置详情**（≥ 6 列或含双栏） | 超宽弹窗 `w-[min(1040px,92vw)]` 或侧滑抽屉 `Drawer`（`w-[640px+]`） | ❌ 依赖横向滚动条查看核心业务列与操作列 |

---

## 2. 🚨 Flex 三段式唯一滚动容器（根治双滚动条与Header/Footer漂移）

在矮屏（如 768px/900px 笔记本屏幕）下，若外层 Modal 容器本身允许滚动或未写 `min-h-0`，会导致**外层遮罩与内层表格出现双滚动条**，或者翻滚数据时标题栏与底部分页/提交按钮一起滚出视口。

### 标准 CSS / Tailwind 骨架（React / Vue 通用）
```html
<!-- 1. 外壳锁死最大视口高度并裁切溢出，严禁外壳自己 scroll -->
<div class="flex flex-col w-[min(960px,92vw)] h-[min(680px,85vh)] overflow-hidden rounded-lg">
  <!-- 2. Header 锁定不缩放，固定停留顶部 -->
  <header class="shrink-0 flex items-center justify-between px-5 py-3.5 border-b">
    <h3 class="text-sm font-semibold truncate">弹窗标题</h3>
  </header>

  <!-- 3. 若有固定筛选栏，放在滚动区外部且标 shrink-0 -->
  <div class="shrink-0 px-5 py-3 border-b">...筛选条件...</div>

  <!-- 4. 唯一滚动域：必须同时具备 flex-1 + min-h-0 + overflow-y-auto -->
  <main class="flex-1 min-h-0 overflow-y-auto px-5 py-4">
    <!-- 列表/表单内容；内部表格禁再套固定 height 产生第二条竖向滚动条 -->
  </main>

  <!-- 5. Footer 锁定不缩放，分页与主按钮永远贴底可见 -->
  <footer class="shrink-0 flex items-center justify-between px-5 py-3 border-t">
    ...分页器 / 取消与确定按钮...
  </footer>
</div>
```

> **核心防坑机理**：Flex 纵向容器的子项默认 `min-height: auto`，若遗漏 **`min-h-0`**，子内容会把 `<main>` 无限撑高并直接顶破外壳或挤出页面外层滚动条；表格内已有外层 `<main>` 滚动时，禁止再对 `<tbody>` 套设固定高度制造嵌套双滚动条。
