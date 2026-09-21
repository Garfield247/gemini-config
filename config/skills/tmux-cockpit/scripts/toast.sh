#!/usr/bin/env bash
# ==============================================================================
# toast.sh: 赛博战斗舱状态栏广播通知脚本
# 用法: toast.sh "<message>" [duration_ms]
# ==============================================================================

set -e

MSG="${1:-🚀 [agy] 交付完成}"
DURATION="${2:-4000}"

if [ -n "$TMUX" ]; then
    tmux display-message -d "$DURATION" "$MSG"
else
    echo "$MSG"
fi
