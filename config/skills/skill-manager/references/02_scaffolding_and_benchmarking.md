# 技能脚手架与开源生态对标原则 (Scaffolding & Benchmarking)

## 1. 🚨 强制前置开源生态对标 (Mandatory Benchmarking)

- 绝对禁止仅凭主观臆断闭门造车编写 Skill；
- 必须扫描外部主流开源社区与顶尖黑马（如 `obra/superpowers`、`awesome-cursorrules`、SWE-bench）；
- 先向用户出具简要《生态对标与吸收报告》，明确吸收了哪些闪光点，确认后再行落地。

---

## 2. 技能标准化目录脚手架

```text
agent-skill-<name>/
├── SKILL.md                    # 根目录技能入口（人类/工具通读）
├── skills/
│   └── <name>/
│       └── SKILL.md            # 规范嵌套入口（适配原生探测）
├── references/                 # 渐进式专业参考子手册目录
├── README.md                   # GitHub 主页介绍与安装指引
└── LICENSE                     # Apache 2.0 / MIT 开源协议
```

### 核心规范红线
- 命名统一：GitHub 仓库命名为 `agent-skill-<topic>`，本地目录采用 kebab-case；
- 彻底脱敏：严禁包含任何内部私有域名、公司专有代号或敏感接口。
