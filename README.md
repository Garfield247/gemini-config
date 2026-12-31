# gemini-config

面向 **Google Antigravity / Gemini** 的研发全局规范、23 个渐进式工程技能库与 8 个本地自动化门禁 Hook 配置。

---

## 环境前提

- **操作系统**：macOS / Linux（Windows 暂未提供原生 Hook 适配）
- **运行时**：`python3`（建议 `>= 3.10`；全部 Hook 与内置脚本仅依赖 Python 标准库，**无需 `pip` 或 `jq` 等外部工具**）
- **客户端**：完整 Hook 能力需支持 `hooks.json` 协议的 Antigravity 环境；其他 AI 客户端可直接取用 `GEMINI.md` 与 `config/skills/`。

---

## 安装与接入

### 方式一：全新环境（本机尚无 `~/.gemini`）

```bash
git clone https://github.com/Garfield247/gemini-config.git ~/.gemini
```

### 方式二：已有 Antigravity 运行目录（推荐，不覆盖本机配置与会话数据）

已安装过 Antigravity 的机器上 `~/.gemini` 通常非空（包含本机的 `config.json`、`mcp_config.json`、会话数据等），请克隆到独立目录后软链核心配置：

```bash
git clone https://github.com/Garfield247/gemini-config.git ~/gemini-config

# 备份已有文件（如有）
[ -e ~/.gemini/GEMINI.md ] && mv ~/.gemini/GEMINI.md ~/.gemini/GEMINI.md.bak
[ -e ~/.gemini/config/hooks.json ] && mv ~/.gemini/config/hooks.json ~/.gemini/config/hooks.json.bak

# 软链全局规则、Hook 配置、门禁脚本与技能库
mkdir -p ~/.gemini/config
ln -s ~/gemini-config/GEMINI.md ~/.gemini/GEMINI.md
ln -s ~/gemini-config/config/hooks.json ~/.gemini/config/hooks.json
ln -s ~/gemini-config/config/scripts ~/.gemini/config/scripts
ln -s ~/gemini-config/config/skills ~/.gemini/config/skills
```

> 本仓库的 `.gitignore` 已排除本机运行时文件（`config.json`、`mcp_config.json`、`post_mortems/`、`projects/` 等），直接接入不会覆写你的私有凭证与个人设置。

---

## 仓库结构

```text
.
├── GEMINI.md               # 全局交互协议、工程原则、核心红线与三态文档规范
├── config/
│   ├── hooks.json          # SessionStart / PreInvocation / PreToolUse 门禁编排
│   ├── scripts/            # 8 个零外部依赖 Python 门禁与自动路由脚本
│   └── skills/             # 23 个研发工程技能（主干 <= 60 行 + references/）
└── .gitignore              # 严格隔离运行时状态、凭据与私有扩展技能
```

---

## 自动门禁与路由 Hooks（`config/hooks.json`）

| 触发阶段 | 脚本 | 职责 |
| :--- | :--- | :--- |
| `SessionStart` | `auto_route_skills.py` | 扫描 `go.mod` / `pyproject.toml` / `package.json` 等特征自动路由技能并注入复用符号快照 |
| `PreInvocation` | `remind_go_zero_api.py` | 编辑 `*.api` 后提醒同步执行 `Makefile` 代码生成 |
| `PreToolUse` (文件写入) | `check_go_swallow.py` | 拦截 `.go` 中未显式豁免的空白标识符短变量赋值（`_ :=`） |
| `PreToolUse` (文件写入) | `check_go_zero_generated.py` | 禁止直接手改 `goctl` 自动生成的 `internal/types/`、`internal/handler/` 等代码 |
| `PreToolUse` (文件写入) | `check_go_zero_api_comments.py` | 强制 `.api` 出入参具名字段携带行尾中文注释与枚举/量纲说明 |
| `PreToolUse` (文件写入) | `check_frontend_ui_guard.py` | 拦截 React/Vue/HTML 写入中的表情图标混用、高频排版返工反模式 |
| `PreToolUse` (命令执行) | `check_go_zero_command.py` | 拦截裸跑 `goctl` 命令，自动检索 `Makefile` 可用目标 |
| `PreToolUse` (命令执行) | `check_shell_antipatterns.py` | 拦截反模式与高危 Shell 调用 |

---

## 内置技能清单（23 个）

- **通用研发与协作**：`code-review`、`codebase-reconnaissance`、`systematic-debugging`、`technical-design`、`project-documentation`、`git-workflow-mastery`、`skill-manager`、`tmux-cockpit`
- **后端与语言栈**：`golang-base`、`go-zero-development`、`python-base`、`python-fastapi`、`python-crawler`、`python-scripting`、`hyperf-framework`
- **前端与界面排版**：`react-nextjs`、`vue3`、`frontend-vanilla`、`ui-layout`
- **数据、中间件与容器**：`mysql-mastery`、`redis-mastery`、`rabbitmq-mastery`、`docker-mastery`

---

## 自定义提示

- [GEMINI.md](GEMINI.md) 约束了简体中文交流、中文动宾格式 Commit、测试与提交门禁；如需英文输出或调整约束强度，可按团队习惯直接修改。
- `skill-manager` 中的多仓分发工作流默认面向独立技能仓库目录结构，不影响其余 22 个技能在任意工作区中的正常加载。
