#!/usr/bin/env bash
# ==============================================================================
# send_observer.sh: 赛博战斗舱观测台安全投递脚本
# 用法: send_observer.sh "<command>"
# ==============================================================================

set -e

if [ -z "$TMUX" ]; then
    echo "⚠️  [tmux-cockpit] 当前不在 Tmux 环境中，降级为普通执行"
    eval "$@"
    exit 0
fi

CMD="$*"
if [ -z "$CMD" ]; then
    echo "Usage: $0 <command>"
    exit 1
fi

OBS_PANE=$(tmux show-environment AGY_OBSERVER_PANE 2>/dev/null | cut -d= -f2 || true)

# 检查 OBS_PANE 是否仍然物理存活
PANE_EXISTS=false
if [ -n "$OBS_PANE" ]; then
    if tmux list-panes -F "#{pane_id}" 2>/dev/null | grep -q "^${OBS_PANE}$"; then
        PANE_EXISTS=true
    fi
fi

if [ "$PANE_EXISTS" = false ]; then
    # 若观测窗格不存在或被关闭，平滑切出新的观测窗格 (高 35%)
    OBS_PANE=$(tmux split-window -v -b -p 35 -P -F "#{pane_id}")
    tmux set-environment AGY_OBSERVER_PANE "$OBS_PANE"
fi

# 向观测台投递指令并回车执行
tmux send-keys -t "$OBS_PANE" "$CMD" C-m
echo "🚀 [tmux-cockpit] 已成功投递至观测台 ($OBS_PANE): $CMD"
