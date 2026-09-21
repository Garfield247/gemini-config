#!/usr/bin/env bash
# ==============================================================================
# capture_observer.sh: 观测台屏幕缓冲区双向捕获脚本 (双向闭环核心)
# 用法: capture_observer.sh [lines]
#   - lines: 抓取尾部行数 (默认 30 行)
# ==============================================================================

set -e

LINES="${1:-30}"

if [ -z "$TMUX" ]; then
    echo "⚠️  [tmux-cockpit] 当前不在 Tmux 环境中，无法捕获窗格"
    exit 0
fi

OBS_PANE=$(tmux show-environment AGY_OBSERVER_PANE 2>/dev/null | cut -d= -f2 || true)

if [ -z "$OBS_PANE" ] || ! tmux list-panes -F "#{pane_id}" 2>/dev/null | grep -q "^${OBS_PANE}$"; then
    echo "⚠️  [tmux-cockpit] 观测台 ($OBS_PANE) 不存在或未就绪"
    exit 1
fi

# 捕获观测台最后 N 行输出并打印到 stdout
tmux capture-pane -p -t "$OBS_PANE" -S -"$LINES"
