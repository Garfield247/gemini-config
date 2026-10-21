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

---

## 3. 定期巡检脱水 SOP 与 Git 忽略规则感知

### 3.1 技能库定期巡检脱水命令 (De-bloat Audit)
在技能库演进维护中，定期执行行数巡检，防止文档悄然复胖：
```bash
# 1. 检查主干行数 (必须 <= 60 行)
wc -l ~/.gemini/config/skills/*/SKILL.md | sort -n

# 2. 检查子手册行数 (警戒线: > 150 行需立即脱水)
wc -l ~/.gemini/config/skills/*/references/*.md | sort -n
```

### 3.2 Git 精准暂存与忽略规则感知 (Git Hygiene)
1. **显式精准暂存**：提交改动必须使用 `git add config/skills/<name>/`，**坚决禁止 `git add .`**；
2. **感知 .gitignore 边界**：注意某些企业内部特定周报/私有技能（如 `dingtalk-weekly-report`）可能在项目 `.gitignore` 中被忽略，提交前先通过 `git check-ignore` 识别状态；
3. **原子提交闭环**：改动必须伴随 Conventional Commits 规范描述（如 `refactor(skill): ...`），严禁修改后裸奔交付。

