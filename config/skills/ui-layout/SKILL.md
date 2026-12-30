---
name: ui-layout
description: >-
  中后台与高密度工作台 UI 排版铁律。涉及 React/Vue/HTML 弹窗、表格、筛选栏、列表面板、消息流容器或表单布局时自动激活。
---

# 中后台与工作台 UI 排版防返工规范 (UI Layout Discipline)

本技能治理解耦前端界面高频排版返工问题（弹窗尺寸跳动、双滚动条、列宽挤压、信息过载、气泡误用与控件不统一），保持框架无关（通配 Tailwind/CSS 及主流组件库）。

---

## 1. 核心铁律与绝对红线 (Core Redlines)

1. 🚨 **弹窗定高稳态与唯一滚动容器 (Modal Stability & Single Scroll)**：
   - 列表/详情弹窗强制固定高度（如 `h-[min(680px,85vh)]`），加载态、空态、少数据与满页数据共用同一外框尺寸，**严禁高度随数据行数跳动**；
   - 外框采用 `flex flex-col max-h-[85vh] overflow-hidden` ➔ Header 与 Footer `shrink-0` 锁死不动 ➔ 仅 Body 承担唯一 `flex-1 min-h-0 overflow-y-auto`（**严禁内外双滚动条与窄弹窗横向滚动**；宽表直接用 `960px+` 大弹窗或 Drawer 抽屉）。
2. 🚨 **筛选栏防互盖与表格主次重心分配**：
   - 筛选栏用 `flex-wrap` + `min-w` 下限保护，双时间范围组件预留独立宽度，严禁窄屏下相互压盖；
   - 表格主名称列弹性占余宽（`min-w-0` + 截断），ID/时间/状态/操作列给足固定宽并标 `whitespace-nowrap shrink-0`；主标识字号/字重明显高于辅助列（节点/来源降为 `12px` 次级灰字）。
3. 🚨 **面板统一、核心操作首屏锁定与容器语义纯净**：
   - 同面板共用统一边框/圆角/背景阶梯；次级长内容默认折叠或限高滚动，核心操作与输入区锁在首屏可见；禁止重复拼接实体前缀与平铺非必要角标；
   - **对话气泡仅限文本/引用消息**：图片、视频、链接卡片、系统状态提示独立渲染无气泡容器，严禁外包聊天气泡。
4. 🚨 **折行保护、统一控件体系与文案极简**：
   - 按钮/Tag/表头标 `whitespace-nowrap shrink-0` 防错位；宽容器内长文本/URL 先占满可用空间再 `truncate`（配 Tooltip/展开），禁硬写死过窄 `max-w`；
   - **统一主站矢量图标库与组件库控件**：禁混用 Emoji 图标与原生 `<input type="date">` / `alert`（受 `check_frontend_ui_guard.py` 拦截）；条件低频动作收敛为图标 + Tooltip；页头/Tab/表单删光解释性长句与重复标签。

---

## 2. 标准布局自检流程 (Pre-Delivery Layout Check)

1. **定容器与滚动域**：先敲定弹窗/抽屉定高骨架与唯一 `min-h-0 overflow-y-auto` 滚动层；
2. **分列宽与视觉层级**：核对筛选栏断点换行、主次列宽字号及长文本截断策略；
3. **清杂质与对齐控件**：剔除多余气泡外框、Emoji 图标、原生表单控件、低频占屏按钮与啰嗦说明文案。

---

## 3. 渐进式专业参考手册 (Progressive Disclosure References)

| 场景模块 | 参考子文档 | 核心涵盖规范 |
| :--- | :--- | :--- |
| **弹窗、抽屉与唯一滚动域** | [01_modal_drawer_and_scroll_lock.md](references/01_modal_drawer_and_scroll_lock.md) | • 弹窗定高稳态、`flex-1 min-h-0` 唯一滚动骨架、宽表抽屉选型与防双滚动条清单 |
| **表格、筛选栏与文本截断** | [02_table_filter_and_text_truncation.md](references/02_table_filter_and_text_truncation.md) | • 筛选栏防重叠、时间区间容器宽度、表格主次列序/字号与 `min-w-0` 防早截断范式 |
| **信息密度、容器与控件文案** | [03_density_containers_controls_and_copy.md](references/03_density_containers_controls_and_copy.md) | • 首屏优先级与去重折叠、媒体无气泡容器边界、控件体系统一及界面文案脱水规范 |
