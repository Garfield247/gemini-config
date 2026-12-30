---
name: skill-manager
description: >-
  AI Agent 技能全生命周期治理、结构化消融剪枝 (Meditate)、历史会话挖矿 (Ruminate)、脱敏建仓与多端同步规范。当新建/优化/巡检 Skill 或跨端同步时自动激活。
---

# Agent 技能管理、结构化消融与自我进化治理规范 (Skill Manager)

## 1. 核心铁律与绝对红线 (Core Redlines)

1. 🚨 **把教训编码进结构，删减重复散文 (Encode Lessons in Structure & Prune Prose)**：
   - 凡可被 `PreToolUse` 钩子、Linter、强类型 Schema 或单元测试物理卡死的规则，**优先编码为可执行检查并立即删减 Prompt 中重复啰嗦的散文叮嘱**（文字指令是缺乏结构化约束的症状，严禁既挂硬钩子又留大段文字双倍烧 Token）。
2. 🚨 **三高留存门槛与常驻 `description` 极简红线 (Meditate Quality Bar)**：
   - 规则仅在满足 **高信号（无此条 AI 必错） / 高频次（跨会话反复出现） / 高杀伤（错了造成严重返工或线上事故）** 之一时才允许留存；
   - **常驻上下文防膨胀**：所有 `SKILL.md` 顶部的 YAML `description` 每轮常驻注入系统提示词，**强制控制在 ≤ 90 字（1~2 句：核心定位 + 独特触发条件）**，严禁在 `description` 中堆砌子目录细目；主干 **45~60 行**，子手册 **60~120 行**。
3. 🚨 **元认知进化闭环与普适性提纯 (`Reflect -> Ruminate -> Meditate`)**：
   - 单次纠偏先判是否为跨业务通用模式（通过“普适性三问”剔除项目私有业务逻辑），**严禁静默篡改技能库**，须先出具提案征询确认；
   - 定期运行 `scripts/ruminate_transcripts.py` 挖掘历史会话用户纠正原话，仅提炼**出现 ≥ 2 次**的真实摩擦模式，丢弃单次偶发噪音。
4. 🚨 **开源对标、彻底脱敏与多端原子同步**：
   - 新建/重大演进前必须对标社区前沿标杆；仓库统一命名 `agent-skill-<topic>`，**0 私有代号/域名残留**；
   - 改动闭环同步 `~/.gemini`（`gemini-config`）、`~/Documents/ai/skills/` 与 `agent-skills` 中央索引，显式精准 `git add`。

---

## 2. 标准治理工作流 (Workflow SOP)

1. **挖矿与嗅探 (`Reflect / Ruminate`)**：从当前纠偏或 `python3 ~/.gemini/config/skills/skill-manager/scripts/ruminate_transcripts.py --signals-only` 提取高频摩擦；
2. **结构化分流**：优先评估能否下沉为 `~/.gemini/config/scripts/` 钩子或静态门禁；确需推理判断的再进入技能编撰；
3. **高熵编撰与剪枝 (`Meditate`)**：严控 YAML `description` ≤ 90 字与主干/子手册行数预算，合并重叠条款、剔除教科书常识；
4. **验证与多仓同步**：执行 `wc -l`、Markdown 围栏闭合与脱敏扫描，同步推送到 GitHub 各独立技能仓与 `gemini-config`。

---

## 3. 渐进式专业参考手册 (Progressive Disclosure References)

| 场景模块 | 子手册路径 | 核心涵盖规范 |
| :--- | :--- | :--- |
| **进化闭环、历史挖矿与提纯** | [01_self_evolution_protocol.md](references/01_self_evolution_protocol.md) | `Reflect/Ruminate/Meditate` 闭环、结构化优先分流、普适性三问与提案卡片 |
| **脚手架、常驻瘦身与防臃肿** | [02_scaffolding_and_benchmarking.md](references/02_scaffolding_and_benchmarking.md) | 开源对标、双重兼容脚手架、`description` ≤ 90 字常驻预算与去水脱脂三红线 |
| **全生命周期巡检与多仓同步** | [03_lifecycle_sop_and_github_sync.md](references/03_lifecycle_sop_and_github_sync.md) | 五步发布闭环、`wc -l` 与围栏巡检命令、双机/中央索引精准 Git 同步 SOP |
