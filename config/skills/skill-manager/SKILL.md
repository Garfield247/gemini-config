---
name: skill-manager
description: >-
  AI Agent 技能全生命周期管理、自我进化感知、规范脚手架创建、脱敏审查、GitHub 建仓与中央索引库同步治理技能。
  当用户需要新建/优化 Skill、在研发过程中嗅探到技能缺失或优化场景、或进行跨环境同步时自动激活。
---

# Agent 技能管理与自我进化治理工程规范 (Skill Manager)

## 核心铁律与绝对红线 (Core Redlines)
1. 🚨 **元认知雷达与主动提案门禁**：敏锐嗅探新技能孵化、滞后漏洞与排障经验；**严禁静默篡改**，任务闭环后出具卡片征询确认；
2. 🚨 **普适性提纯过滤门禁 (Generalization Filter Gate)**：从实战项目提炼规约时，**坚决排除业务工程特定逻辑**，仅提炼跨场景通用、语言与框架本质的工程红线；
3. 🚨 **量化预算与防臃肿脱水门禁 (Anti-Bloat & Token Hygiene)**：**主干 45~60 行，子手册 60~120 行**；坚决剔除教科书常识与散文化套话，示例代码严守 3~5 行核心骨架原则；
4. 🚨 **规范脚手架与开源对标原则**：严禁闭门造车，创建前必须对标社区顶尖黑马；仓库命名统一采用 `agent-skill-<topic>`，彻底脱敏；
5. 🚨 **中央索引、双机同步与 Git 闭环**：新技能联动更新 `agent-skills` 中央索引与 `gemini-config` 私有仓，显式精准暂存，严禁修改后裸奔交付。

## 标准管理工作流 (Workflow SOP)
1. **机会嗅探与普适性提纯**：识别技能盲区，执行“普适性三问”过滤业务特定噪音；
2. **主动提案与开源对标**：出具演进提案卡片，扫描社区优秀实践并输出紧凑架构；
3. **高熵编撰与脱敏审查**：按量化行数预算编写主干与子手册，消除私有信息与冗余废话；
4. **多端同步与闭环审计**：推送到 GitHub 并在多端注册生效，定期运行 `wc -l` 巡检脱水。

## 渐进式专业参考手册 (Progressive Disclosure References)
更深入的触发协议、脚手架规范与多端同步 SOP，按需调阅：

| 场景模块 | 子手册路径 | 核心涵盖规范 |
| :--- | :--- | :--- |
| **自我进化与普适提纯** | [01_self_evolution_protocol.md](references/01_self_evolution_protocol.md) | 三大触发感知维度、主动提案卡片、实战经验普适性提纯三问门禁 |
| **脚手架与防臃肿脱水** | [02_scaffolding_and_benchmarking.md](references/02_scaffolding_and_benchmarking.md) | 开源标杆对标规范、标准脚手架、量化行数预算与三大防反弹脱水红线 |
| **全生命周期与巡检同步** | [03_lifecycle_sop_and_github_sync.md](references/03_lifecycle_sop_and_github_sync.md) | 技能生命周期五步闭环、双机私有仓同步、定期 `wc -l` 巡检脱水 SOP 与 Git 感知 |
