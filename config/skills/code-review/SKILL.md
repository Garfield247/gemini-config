---
name: code-review
description: >-
  生产级代码变更审查 (Diff/PR)、全仓质量体检 (Audit) 与技术债盘点规范。当涉及代码审查、PR 评审、老项目排雷、精简评估或 HACK/TODO 盘点时自动激活。
---

# 代码审查、对抗式三棱镜与技术债治理规范 (Code Review & Audit Skill)

本技能定义执行增量代码变更审查、全仓/模块质量体检与技术债盘点时的意图锚定、动态三棱镜、穿透门禁与渐进式手册索引。

---

## 1. 核心铁律与绝对红线 (Core Redlines)

1. 🚨 **前置意图锚定与关联调用链穿透 (Intent First & Caller Penetration)**：
   - 动工前先用 1~2 句话明确锁定作者真实意图（挑战“代码是否可靠达成该意图”，而非无故偏离质疑需求本身）；
   - 严禁只盯 `git diff` 切片；凡签名、返回值、结构体/Schema 字段或状态语义变更，强制 `rg` 穿透全量上游调用方（callers）、测试桩与配置，拦截“改 A 崩 B”连带故障。
2. 🚨 **按规模动态启用对抗三棱镜与“先减后加” (Dynamic Lenses & Subtract First)**：
   - 按变更体量匹配视角：小改动（`< 50 行`）聚焦 **`Skeptic`**（异常吞没/竞态/边界/假单测）；中改动（`50~200 行`）叠加 **`Architect`**（职责越界/分层破坏/扩展耦合）；大改动（`200+ 行`）派齐 **`Skeptic + Architect + Minimalist`**（先减后加/删单调用点抽象/砍无用预留配置）；
   - 重大重构支持按需调用本地异构 CLI（`claude -p` / `codex exec`）交叉盲审，最终由主 Agent 执行 **Lead Judgment（主程裁决）** 去伪存真。
3. 🚨 **无实证不报告与负载锚定六维铁序 (No Case, No Finding)**：
   - 先声明预期并发负载假设；每条问题必须给出**具体触发输入/并发时序与错误后果**，严禁风格说教或含糊的“建议考虑”；
   - 严格排序：`1. Bug -> 2. Risk (越权注入/丢数据/缺事务) -> 3. Scale (TOCTOU/N+1/无界内存) -> 4. Missing Test (缺证伪断言) -> 5. Speed -> 6. Lean`。
4. 🚨 **跨组连续编号四段式交付与只读红线**：
   - 按 `Must fix / Should fix / Nice to have` 跨组连续编号；每条固定含 `现状机理 / 故障触发场景 / 最小修复方案（优先删代码） / 放任后果`，附 `结论 (Verdict)`；审查阶段严禁直接改业务代码，合规范且未超上限的 `HACK` 标记不重复报缺陷。

---

## 2. 标准审查工作流 (Standard Workflow)

1. **锁意图与定规模**：确认审查范围、作者核心意图与预期并发负载，按行数规模选定对抗透镜（或按需拉起异构 CLI 盲审）；
2. **穿调用链与核实证**：垂直追踪入口至落盘数据流，`rg` 全量受影响 callers，逐条回读源码复核空值可达性与死代码零引用；
3. **主程裁决与编号交付**：剔除吹毛求疵的伪问题，按跨组连续编号输出四段式中文报告与放行裁决（Ship / 先修指定编号）。

---

## 3. 渐进式专业参考手册 (Progressive Disclosure References)

| 场景模块 | 参考子文档 | 核心涵盖规范 |
| :--- | :--- | :--- |
| **增量变更与对抗审查** | [01_diff_and_pr_review_sop.md](references/01_diff_and_pr_review_sop.md) | • 规模动态三棱镜 (`Skeptic/Architect/Minimalist`) 与异构 CLI 盲审裁决<br>• 调用链穿透三板斧、六维检查矩阵与四段式报告模板 |
| **全仓与模块质量体检** | [02_repo_quality_audit_sop.md](references/02_repo_quality_audit_sop.md) | • 入口/负载映射、高代价核心链路优先深潜策略<br>• Lean 精简防误伤门禁（尊重框架分层）与 Top-20 报告模板 |
| **技术债台账收割治理** | [03_tech_debt_ledger_harvest.md](references/03_tech_debt_ledger_harvest.md) | • 可审计 `HACK` 标签契约（容量上限 + 升级触发器）<br>• 全仓 `git grep` 降噪扫描、`NO-TRIGGER` 腐烂定级与台账模板 |
