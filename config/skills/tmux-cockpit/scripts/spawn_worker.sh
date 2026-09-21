#!/usr/bin/env bash
# ==============================================================================
# spawn_worker.sh: 多 Agent 战役工兵舱动态派发脚本 (标杆 2 核心)
# 用法: spawn_worker.sh <worker_name> "<command>"
# ==============================================================================

set -e

if [ -z "$TMUX" ]; then
    echo "⚠️  [tmux-cockpit] 当前不在 Tmux 环境中，降级为普通后台执行"
    nohup bash -c "$2" > "/tmp/worker_$1.log" 2>&1 &
    echo "PID: $!"
    exit 0
fi

WORKER_NAME="${1:-worker}"
CMD="$2"

if [ -z "$CMD" ]; then
    echo "Usage: $0 <worker_name> \"<command>\""
    exit 1
fi

# 从当前活动窗格下方切出 35% 空间作为专属工兵舱执行任务
WORKER_PANE=$(tmux split-window -v -p 35 -c "$(pwd)" -P -F "#{pane_id}")

# 设置窗格标题
tmux select-pane -t "$WORKER_PANE" -T "Worker: $WORKER_NAME"

# 将指令投递至工兵舱执行
tmux send-keys -t "$WORKER_PANE" "$CMD" C-m

# 保持主控焦点不动，切回主舱
tmux last-pane

echo "🚀 [工兵派发成功] 名称: $WORKER_NAME | 窗格 ID: $WORKER_PANE"
