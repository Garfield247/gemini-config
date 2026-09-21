#!/usr/bin/env bash
# ==============================================================================
# reap_worker.sh: 战役工兵舱日志回收与资源销毁脚本 (标杆 2 核心)
# 用法: reap_worker.sh <pane_id>
# ==============================================================================

set -e

PANE_ID="$1"

if [ -z "$PANE_ID" ]; then
    echo "Usage: $0 <pane_id>"
    exit 1
fi

if [ -z "$TMUX" ]; then
    exit 0
fi

if ! tmux list-panes -F "#{pane_id}" 2>/dev/null | grep -q "^${PANE_ID}$"; then
    echo "ℹ️  工兵窗格 ($PANE_ID) 已不存在"
    exit 0
fi

echo "=== [工兵舱 $PANE_ID 最终产出日志 (最后 30 行)] ==="
tmux capture-pane -p -t "$PANE_ID" -S -30
echo "================================================="

# 销毁工兵窗格
tmux kill-pane -t "$PANE_ID" 2>/dev/null || true
echo "🧹 [工兵舱 $PANE_ID 已安全销毁回收]"
