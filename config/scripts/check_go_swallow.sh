#!/usr/bin/env bash
# ==============================================================================
# Go 代码防静默吞参/吞返回值门禁钩子 (PreToolUse)
# 作用: 拦截往 .go 文件写入包含空白标识符赋值 (_ :=, _, _ := 等) 的代码，
#       驱动 AI 进行自检、规避静默吞参并按需补充防御性注释或正确消费。
# ==============================================================================
set -euo pipefail

# 1. 从 stdin 读取完整 JSON 上下文
PAYLOAD=$(cat)

# 2. 提取拟写入的目标文件路径
TARGET_FILE=$(echo "$PAYLOAD" | jq -r '
  .toolCall.args.Path // 
  .toolCall.args.path // 
  .toolCall.args.TargetFile // 
  .toolCall.args.targetFile // 
  empty
')

# 仅拦截 .go 文件
if [[ "$TARGET_FILE" != *.go ]]; then
  echo '{"decision": "allow"}'
  exit 0
fi

# 3. 提取拟写入的代码片段 (聚合 write_file / edit_file / write_to_file / replace_file_content / multi_replace_file_content)
CODE_CONTENT=$(echo "$PAYLOAD" | jq -r '
  [
    .toolCall.args.Content,
    .toolCall.args.content,
    .toolCall.args.Replacement,
    .toolCall.args.replacement,
    (.toolCall.args.Edits[]?.Replacement),
    (.toolCall.args.edits[]?.replacement),
    .toolCall.args.CodeContent,
    .toolCall.args.codeContent,
    .toolCall.args.ReplacementContent,
    .toolCall.args.replacementContent,
    (.toolCall.args.ReplacementChunks[]?.ReplacementContent),
    (.toolCall.args.replacementChunks[]?.replacementContent)
  ] | map(select(. != null and . != "")) | join("\n")
')

if [[ -z "$CODE_CONTENT" ]]; then
  echo '{"decision": "allow"}'
  exit 0
fi

# 4. 分析代码行，检测是否存在静默吞参/吞返回值的短变量声明
VIOLATIONS=""
LINE_NUM=0

while IFS= read -r line || [[ -n "$line" ]]; do
  ((LINE_NUM++)) || true
  
  # 去除首尾空白
  trimmed=$(echo "$line" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')
  
  # 忽略空行或以 // 开头的整行注释
  if [[ -z "$trimmed" ]] || [[ "$trimmed" =~ ^// ]]; then
    continue
  fi
  
  # 豁免机制: 若行尾包含明确豁免标签 (如 // NOTE:, // nolint, // ignore, // bypass, // explicit) 则放行
  if echo "$trimmed" | grep -Eq '//[[:space:]]*(NOTE|nolint|ignore|bypass|explicit|TODO)'; then
    continue
  fi
  
  # 检查是否包含短变量赋值语句 :=
  if [[ "$trimmed" == *":="* ]]; then
    # 提取 := 赋值符号左侧的标识符列表部分
    left_part="${trimmed%%:=*}"
    
    # 检查左侧是否包含独立的空白标识符 _
    # 排除 snake_case 变量 (如 my_var, _foo, bar_)
    if echo "$left_part" | grep -Eq '(^|[^a-zA-Z0-9_])_([^a-zA-Z0-9_]|$)'; then
      VIOLATIONS="${VIOLATIONS}Line $LINE_NUM: $trimmed\n"
    fi
  fi
done <<< "$CODE_CONTENT"

# 5. 若发现违规，返回 deny 并提示 AI 进行自省与修正
if [[ -n "$VIOLATIONS" ]]; then
  # 截取前 5 条违规示例
  SAMPLE_VIOLATIONS=$(echo -e "$VIOLATIONS" | head -n 5)
  
  REASON="【Go 代码质量门禁拦截】检测到拟写入的代码包含空白标识符赋值（存在静默吞参、吞 error 或丢弃返回值的风险）：
$SAMPLE_VIOLATIONS

请执行以下决策之一并重新发起写入：
1. 【修正参数】若该返回值或参数需要被消费或校验（特别是 error / context / 参数），请定义对应变量并做正确处理；
2. 【显式豁免】若经业务评估确实无需消费该返回值，请在该行末尾补充明确注释说明丢弃原因（例如: \`// NOTE: 忽略某某返回因...\` 或 \`// nolint\`）。"

  jq -n --arg reason "$REASON" '{
    "decision": "deny",
    "reason": $reason
  }'
  exit 0
fi

# 6. 未触发违规，安全放行
echo '{"decision": "allow"}'
