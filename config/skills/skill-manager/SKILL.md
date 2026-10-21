---
name: skill-manager
description: >-
  AI Agent 技能全生命周期管理、自我进化感知、规范脚手架创建、脱敏审查、GitHub 建仓与中央索引库同步治理技能。
  当用户需要新建/优化 Skill、在研发过程中嗅探到技能缺失或优化场景、或进行跨环境同步时自动激活。
---

# Agent 技能管理与自我进化治理工程规范 (Skill Manager)

本技能定义了 Agent Skills 生态体系的元管理中枢、自我演进雷达、脚手架规范与渐进式手册索引。

---

## 1. 核心铁律与绝对红线 (Core Redlines)

1. 🚨 **元认知雷达与主动提案门禁**：
   - 敏锐嗅探新技能孵化、既有技能滞后漏洞、排障经验升级契机；
   - **严禁静默私自篡改**，必须在任务完成闭环后通过标准提案卡片征询用户确认。
2. 🚨 **前置开源对标原则 (Mandatory Benchmarking)**：
   - 坚决杜绝闭门造车，创建/重构 Skill 前必须扫描外部顶尖实践（SWE-bench, obra/superpowers, awesome-cursorrules）；
   - 先出具《生态对标与吸收报告》获审阅后再落地。
3. 🚨 **规范脚手架与 Progressive Disclosure 架构**：
   - 主干 `SKILL.md` 控制在百行以内，长篇代码与反模式下沉至 `references/`；
   - 仓库命名统一采用 `agent-skill-<topic>`；彻底脱敏内部专有信息。
4. 🚨 **中央索引与双机同步闭环**：
   - 新技能落地后必须联动更新 `agent-skills` 中央索引与 `gemini-config` 私有仓。

---

## 2. 标准开发工作流 (Standard Workflow)

1. **机会嗅探**：识别技能缺失或踩坑场景；
2. **主动提案**：出具标准演进提案卡片；
3. **开源对标**：扫描外部社区优秀标杆并编写精炼主干与子手册；
4. **脱敏审查**：消除一切私有信息；
5. **多端同步**：推送到 GitHub 并在多端注册生效。

---

## 3. 渐进式专业参考手册 (Progressive Disclosure References)

根据具体涉及的业务场景，**按需查阅 `references/` 目录下的专门规约**，严禁将全量子文档一次性无脑全部展开：

| 场景模块 | 参考子文档 | 核心涵盖规范 |
| :--- | :--- | :--- |
| **自我进化协议** | [01_self_evolution_protocol.md](references/01_self_evolution_protocol.md) | • 三大触发感知维度与标准提案卡片模板<br>• 一键闭环演进流水线 |
| **脚手架与开源对标** | [02_scaffolding_and_benchmarking.md](references/02_scaffolding_and_benchmarking.md) | • 开源标杆吸收报告规范<br>• 技能标准脚手架目录结构与脱敏红线 |
| **全生命周期与同步** | [03_lifecycle_sop_and_github_sync.md](references/03_lifecycle_sop_and_github_sync.md) | • 技能全生命周期 5 步闭环 SOP<br>• GitHub 建仓、中央索引库与双机私有仓同步 |
