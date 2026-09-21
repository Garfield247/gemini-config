#!/usr/bin/env bash
# ==============================================================================
# interrupt_observer.sh: 观测台失控/长跑进程优雅中断与熔断脚本
# 用法: interrupt_observer.sh
# ==============================================================================

set -e

if [ -z "$TMUX" ]; then
    echo "⚠️  [tmux-cockpit] 当前不在 Tmux 环境中"
    exit 0
fi

OBS_PANE=$(tmux show-environment AGY_OBSERVER_PANE 2>/dev/null | cut -d= -f2 || true)

if [ -z "$OBS_PANE" ] || ! tmux list-panes -F "#{pane_id}" 2>/dev/null | grep -q "^${OBS_PANE}$"; then
    echo "⚠️  [tmux-cockpit] 观测台 ($OBS_PANE) 不存在"
    exit 0
fi

# 向观测台发送两次 SIGINT (Ctrl+C)
tmux send-keys -t "$OBS_PANE" C-c
sleep 0.2
tmux send-keys -t "$OBS_PANE" C-c
echo "🛑 [tmux-cockpit] 已向观测台 ($OBS_PANE) 发送中断信号 (Ctrl+C)"
