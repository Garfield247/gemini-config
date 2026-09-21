---
name: tmux-cockpit
description: >-
  Tmux 终端多路复用协同、赛博三联屏战斗舱拓扑治理、宿主感知、左上观测台外置投射、
  长耗时测试与微服务后台监控、Toast 状态栏广播及交互审查舱调度工程规范技能。
---

# Tmux 赛博战斗舱协同与外置观测工程规范技能 (Tmux Cockpit Skill)

## 概述 (Overview)

本技能定义了 AI 编码助手在 **Tmux 终端多路复用宿主环境** 与 **赛博三联屏战斗舱（Cockpit）** 下的高阶协同调度、任务外置投射与实时观测工程规范。

在终端/CLI 开发场景中，最致命的交互反模式是：**“在主对话流中执行海量日志输出的黑盒长耗时命令（如并发压测、全量单元测试、编译构建或拉起常驻微服务），导致聊天界面被滚屏淹没卡死、上下文被垃圾 Token 稀释污染”**。
本技能旨在将终端屏幕资源最大化利用，实现：**“右侧专注逻辑架构与决策对话，左上角外置投射实时测试与服务滚屏，左下角留白自主写码，状态栏异步 Toast 广播”** 的极致人机协作心流。

---

# 1. 战术三联屏战斗舱拓扑治理 (The Cockpit Topology)

三联屏由 `agy-dev` 黄金启动器初始化并保持幂等：

```text
+-------------------+-------------------+
|   左上：观测台    |                   |
| (日志/测试/压测)  |     右边：agy     |
|    [高度 35%]     |    (AI 架构师)    |
|   ($OBS_PANE)     |                   |
+-------------------+  🔥 主对话交互舱  |
|   左下：用户工作区|    (默认光标聚焦) |
|  (留白终端 / nvim)|                   |
|    [高度 65%]     |    [宽度 50%]     |
+-------------------+-------------------+
```

### 窗格职能与契约 (Pane Roles)
1. **右侧主舱 (`agy`)**：AI 架构师主交互界面。承担需求对齐、架构设计、原子代码编写与决策收口。严禁在此窗格中直接运行长滚屏或阻塞性服务；
2. **左上观测台 (`AGY_OBSERVER_PANE`)**：动态外部输出终端。专门用于承载 `go test`、`pytest`、`stress_tester` 压测机器人、Docker 构建、微服务日志跟踪等高信息密度输出；
3. **左下工作区 (User Pane)**：用户专属代码与 CLI 主刀区（默认留空终端，或 `-nv` 启动 Neovim），供用户自由发挥，Agent 绝不侵占或向其发送未经授权的指令。

---

# 2. 核心调度与投射协议 (Dispatch SOP)

### 2.1 宿主感知与观测台嗅探 (Sniffing)
在执行耗时超过 5 秒的构建、测试、压测或长跑服务前，Agent 必须按序探测：
```bash
# 1. 探测是否处于 Tmux 宿主环境
if [ -n "$TMUX" ]; then
    # 2. 尝试读取三联屏专属观测窗格 ID
    OBS_PANE=$(tmux show-environment AGY_OBSERVER_PANE 2>/dev/null | cut -d= -f2)
fi
```

### 2.2 外置投射规范 (Projection)
- **场景 A：命中三联屏环境（`$OBS_PANE` 存在）**：
  - **强制优先投射**：使用 `tmux send-keys` 将命令直接投递到左上角观测窗格执行：
    ```bash
    tmux send-keys -t "$OBS_PANE" "<cmd>" C-m
    ```
  - **主会话回显规范**：主对话中仅输出一句轻量提示：
    ```text
    🚀 已将任务 [<task_name>] 投射至左上角观测台实时执行，请通过左上窗格查看实时滚屏。
    ```
- **场景 B：普通单窗格 Tmux 环境（无 `$OBS_PANE`）**：
  - 使用纵向切屏：`tmux split-window -v -p 35 "<cmd>"` 临时切出独立监控窗格，执行完毕由用户按键关闭；
- **场景 C：非 Tmux 纯终端环境**：
  - 降级为标准后台任务调度或输出管道截流（`> /tmp/run.log 2>&1`），仅向主会话汇报退出码与摘要，严禁滚屏污染。

### 2.3 完成广播通知协议 (Toast Notification)
对于运行时间较长的后台任务（全量回归、基准测试、自动化压测、/goal 攻坚完成）：
- **必须调用 Tmux 原生状态栏广播**：
  ```bash
  tmux display-message -d 4000 "🚀 [agy 交付通知] <简明完成摘要，如：E2E 场景自动化测试 16/16 全量通过>"
  ```
- 确保用户即使切走视线或在另一个窗格打字，也能在底部状态栏第一时间捕获交付信号。

### 2.4 可视化审查舱联动 (Git Diff Review)
当用户需要多文件大范围审阅 git diff 时：
- 主动调用系统命令切出 `lazygit` 交互审查舱：
  ```bash
  tmux split-window -h -p 50 "lazygit"
  ```
- 免去用户手动切屏敲命令的摩擦，审阅完毕直接按 `q` 退出自动恢复原布局。

---

# 3. 辅助自动化工具集 (Skill Scripts)

为了彻底杜绝在 Bash 中拼接命令时引发的复杂的单双引号、多行代码转义灾难，本技能随附开箱即用的工程级辅助脚本：

### 3.1 投递观测台：`scripts/send_observer.sh`
```bash
# 用法: send_observer.sh "<完整命令字符串>"
~/.gemini/config/skills/tmux-cockpit/scripts/send_observer.sh "go test -v ./pkg/..."
```

### 3.2 双向闭环屏幕捕获：`scripts/capture_observer.sh`
```bash
# 用法: capture_observer.sh [抓取行数，默认 30]
~/.gemini/config/skills/tmux-cockpit/scripts/capture_observer.sh 50
```
> 💡 **核心价值**：外置任务执行完毕后，Agent 主动调用此脚本读取观测台最后 N 行日志，提取失败断言或错误栈直连 RCA 根因分析，实现真正的**双向闭环**。

### 3.3 优雅中断与熔断：`scripts/interrupt_observer.sh`
```bash
# 用法: interrupt_observer.sh
~/.gemini/config/skills/tmux-cockpit/scripts/interrupt_observer.sh
```
> 💡 **核心价值**：当观测台跑的微服务、长时间压测或网络连接卡死时，一键发送 `C-c` 信号温柔熔断，绝不影响主对话。

### 3.4 状态栏 Toast：`scripts/toast.sh`
```bash
# 用法: toast.sh "<通知内容>"
~/.gemini/config/skills/tmux-cockpit/scripts/toast.sh "全量压测已完成，QPS: 12500，P99: 18ms"
```

### 3.5 [标杆 2] 动态工兵舱派发：`scripts/spawn_worker.sh`
```bash
# 用法: spawn_worker.sh <worker_name> "<command>"
~/.gemini/config/skills/tmux-cockpit/scripts/spawn_worker.sh "stress-tester" "go run scripts/stress_tester/main.go -c 100"
```
> 💡 **核心价值**：借鉴 `agtx` 黑板模式，主控一键切出工兵窗格挂机执行并行任务，主控会话无需等待，保持思考流。

### 3.6 [标杆 2] 工兵舱日志回收与销毁：`scripts/reap_worker.sh`
```bash
# 用法: reap_worker.sh <pane_id>
~/.gemini/config/skills/tmux-cockpit/scripts/reap_worker.sh "%25"
```
> 💡 **核心价值**：异步提取工兵舱最终输出产物后自动安全销毁窗格，实现资源零残留自闭环。

### 3.7 [标杆 3] 声明式战斗舱管理与自愈中枢：`scripts/cockpit_manager.py`
```bash
# 1. 结构化 JSON 查看当前战斗舱全部窗格状态 (尺寸、PID、前台命令、活跃窗格)
~/.gemini/config/skills/tmux-cockpit/scripts/cockpit_manager.py status

# 2. 智能拓扑自愈 (若观测台或窗格受损，秒级重建自愈)
~/.gemini/config/skills/tmux-cockpit/scripts/cockpit_manager.py heal
```

---

# 4. 防御性工程红线 (Redlines)

1. 🚨 **严禁在主交互舱跑长滚屏命令**：测试日志超过 50 行或常驻服务，严禁在主会话直接运行导致记忆与屏幕雪崩；
2. 🚨 **严禁篡改用户主刀区**：左下角用户工作区严禁通过 `send-keys` 注入任何未经许可的内容；
3. 🚨 **必须提供命令退出码与铁证收口**：投射至观测台的任务，在主会话中声称“完成”前，必须通过 `capture_observer.sh` 读取日志并确认退出状态；
4. 🚨 **优雅自愈原则**：若投递时目标 `$OBS_PANE` 已失效（被用户手动 `x` 关闭），自动调用 `cockpit_manager.py heal` 或降级 `split-window` 切出新窗格并重新绑定，绝不报错卡死；
5. 🚨 **工兵舱生命周期自闭环**：通过 `spawn_worker.sh` 派发的临时工兵舱，任务结束必须调用 `reap_worker.sh` 安全回收。
