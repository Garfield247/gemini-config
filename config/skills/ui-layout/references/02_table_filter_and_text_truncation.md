# 表格、筛选栏列宽配比与文本截断规范 (Table, Filter & Truncation)

## 1. 筛选栏排布与双时间范围防压盖铁律

- **容器自适应换行**：筛选区统一使用 `flex flex-wrap items-center gap-2.5`，严禁单行硬排不折行导致控件被挤出右边界或相互重叠；
- **控件最小宽度保底**：
  - 关键词搜索框：`min-w-[200px]`（自适应伸展不超过 `280px`）；
  - 状态/分类下拉框：`min-w-[130px]` ~ `160px`（`shrink-0`）；
  - **日期/时间范围选择器**：双日期时间组件（`YYYY-MM-DD HH:mm` 起止）内部文字长，**必须预留 `min-w-[260px]`~`320px` 独立宽度**，窄容器（如弹窗内筛选栏）直接拆分为独立的起止选择器或占满整行，严禁通过负边距或固定 `w-40` 导致文字与日历图标互相压盖。

---

## 2. 表格列宽分配与视觉重心顺序

| 列职责分类 | 列宽与折行策略 | 视觉字号与样式层级 |
| :--- | :--- | :--- |
| **主识别列**（名称、标题、会话摘要） | 弹性占据剩余宽度（`min-w-[180px]` + 单行 `truncate`），作为整行视觉第一焦点 | **主字重/字号**：`text-sm font-medium text-foreground`（14px 深色） |
| **关键业务状态 / 数值指标** | 按内容定宽（`w-[100px]`~`120px`），标签禁止折行（`whitespace-nowrap`） | 标准清晰色阶徽章，`tabular-nums` 等宽数字对齐 |
| **次要辅助列**（节点、来源渠道、创建人、短 ID） | 紧凑定宽（`w-[90px]`~`140px`），列位置靠后 | **主动降级**：`text-xs text-muted-foreground`（12px 灰字），严禁比主名称列更粗更大 |
| **时间列** | 固定足够宽度（日期时间 `w-[156px]`，`MM-DD HH:mm` `w-[116px]`），`whitespace-nowrap tabular-nums` | `text-xs text-muted-foreground`，严禁日期与时分被挤成两行错位 |
| **操作列** | 固定 `w-[100px]`~`140px`（必要时 `sticky right-0`），内部按钮 `whitespace-nowrap shrink-0` | 低频动作收敛为图标按钮 + Tooltip，避免撑宽整列挤占业务列 |

---

## 3. 文本折行保护与“禁过早硬截断”原则

1. **交互微组件绝对禁折行**：按钮文字、Tag 标签、Tab 页签、表头 `<th>` 全部标配 **`whitespace-nowrap shrink-0`**，禁止窄屏下把“查看详情”折成上下两行。
2. **弹性截断替代硬写死 `max-w`**：
   - 在 Flex 子元素中做单行省略，**父容器与当前项必须加 `min-w-0`** 才能触发 `truncate`（`overflow-hidden text-ellipsis whitespace-nowrap`），同时允许内容**先吃满可用空间再省略**；
   - **反模式禁止**：当右侧仍有大片空白时，严禁在卡片标题或链接 URL 上写死 `max-w-[140px]` 过早截断有效信息；所有被 `truncate` 截断的文本（尤其 URL/长标题）必须提供悬停 Tooltip 完整展示或支持点击展开。
