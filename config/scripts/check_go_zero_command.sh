#!/usr/bin/env bash
# ==============================================================================
# go-zero 裸跑 goctl 命令前置门禁 (PreToolUse)
# 作用: 拦截直接在终端裸跑 goctl 命令，强制 AI 优先调用 Makefile 中定义的标准构建命令。
# ==============================================================================
set -euo pipefail

PAYLOAD=$(cat)

CMD=$(echo "$PAYLOAD" | jq -r '
  .toolCall.args.CommandLine // 
  .toolCall.args.commandLine // 
  empty
')

CWD=$(echo "$PAYLOAD" | jq -r '
  .toolCall.args.Cwd // 
  .toolCall.args.cwd // 
  empty
')

# 仅拦截调用了 goctl 的命令
if ! echo "$CMD" | grep -Eq '(^|[[:space:];&|])goctl([[:space:]]|$)'; then
  echo '{"decision": "allow"}'
  exit 0
fi

# 检查当前目录及上层目录是否存在 Makefile
TARGET_DIR="${CWD:-$(pwd)}"
HAS_MAKEFILE=false

dir="$TARGET_DIR"
for _ in {1..5}; do
  if [[ -f "$dir/Makefile" || -f "$dir/makefile" ]]; then
    HAS_MAKEFILE=true
    break
  fi
  parent=$(dirname "$dir")
  if [[ "$parent" == "$dir" ]]; then
    break
  fi
  dir="$parent"
done

# 如果存在 Makefile，强制使用 make 目标
if [ "$HAS_MAKEFILE" = true ]; then
  # 允许豁免标记: 如果用户指令中显式要求裸跑 goctl (可在命令前加注释 # bypass-goctl)
  if echo "$CMD" | grep -Eq '#[[:space:]]*bypass-goctl'; then
    echo '{"decision": "allow"}'
    exit 0
  fi

  REASON="【go-zero 构建门禁拦截】检测到尝试直接裸跑 goctl 命令: \`$CMD\`！

根据工程红线准则：
1. 坚决禁止在终端直接执行任何裸 goctl 命令，杜绝手敲参数不一致导致的破坏性覆盖；
2. 当前项目根目录下已存在 Makefile，请先检查 Makefile 中的契约生成目标（如 \`make api\`、\`make gen-api\`、\`make rpc\`）；
3. 必须通过执行对应的 \`make <target>\` 来生成代码。"

  jq -n --arg reason "$REASON" '{
    "decision": "deny",
    "reason": $reason
  }'
  exit 0
fi

# 若项目确无 Makefile，放行
echo '{"decision": "allow"}'
