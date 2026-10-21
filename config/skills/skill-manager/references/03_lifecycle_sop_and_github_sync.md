# 技能全生命周期 SOP 与多端同步 (Lifecycle & Sync)

## 1. 技能生命周期五步闭环

```text
1. 需求与黑马调研 (Benchmarking)
   ↓
2. 编撰标准规范与 Progressive Disclosure 拆分 (Drafting)
   ↓
3. 脱敏与合规审查 (Desensitization)
   ↓
4. GitHub 自动建仓与初始提交 (Git Init & Push)
   ↓
5. 注册中央索引库与多端生效 (Registry & Sync)
```

---

## 2. 中央索引库与多环境双机同步

1. **中央索引注册**：在 `agent-skills` 仓库的 `registry.json` 中追加元数据，并更新 `README.md` 索引表；
2. **本地配置落地**：写入 `~/.gemini/config/skills/<name>/SKILL.md`；
3. **工作区沉淀**：同步至 `~/Documents/ai/skills/agent-skill-<name>`；
4. **双机同步闭环**：提交并推送到 `Garfield247/gemini-config`，保证另一台工作机无感同步。
