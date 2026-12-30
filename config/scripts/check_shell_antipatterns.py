#!/usr/bin/env python3
# ==============================================================================
# 终端 Shell 反模式硬门禁 (PreToolUse: run_command)
# 作用: 拦截浪费 Agent 轮次与上下文 Token 的裸 sleep 阻塞等待及 while-sleep 盲轮询命令，
#       引导 Agent 使用后台任务完成自动唤醒通知、WaitMsBeforeAsync 或 schedule 定时器。
# ==============================================================================
from __future__ import annotations

import json
import re
import shlex
import sys
from pathlib import Path
from typing import Final

BYPASS_RE: Final[re.Pattern[str]] = re.compile(r"#\s*bypass-sleep\b", re.IGNORECASE)
SHELL_SPLIT_RE: Final[re.Pattern[str]] = re.compile(r"(?:&&|\|\||[;|\n`])|\$\(")
DURATION_NUM_RE: Final[re.Pattern[str]] = re.compile(r"^(\d+(?:\.\d+)?)([smhd]?)$", re.IGNORECASE)
LOOP_KEYWORDS: Final[frozenset[str]] = frozenset({"do", "then", "else"})


def _parse_sleep_seconds(arg: str) -> float | None:
    m = DURATION_NUM_RE.match(arg.strip())
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    if unit == "m":
        return val * 60.0
    if unit == "h":
        return val * 3600.0
    if unit == "d":
        return val * 86400.0
    return val


def detect_sleep_violation(cmd: str) -> str | None:
    if BYPASS_RE.search(cmd):
        return None

    segments = [s.strip() for s in SHELL_SPLIT_RE.split(cmd) if s.strip()]
    if not segments:
        return None

    has_while_loop = bool(re.search(r"\b(?:while|until)\b", cmd))

    for seg in segments:
        cleaned = seg.lstrip("(").rstrip(")").strip()
        if not cleaned or cleaned.startswith("#"):
            continue
        try:
            tokens = shlex.split(cleaned, comments=True)
        except ValueError:
            tokens = cleaned.split()
        if not tokens:
            continue

        # 剥离循环流控前缀如 `do sleep 2`
        idx = 0
        while idx < len(tokens) and tokens[idx] in LOOP_KEYWORDS:
            idx += 1
        if idx >= len(tokens):
            continue

        prog = Path(tokens[idx]).name
        args = tokens[idx + 1 :]
        if prog != "sleep":
            continue

        secs = _parse_sleep_seconds(args[0]) if args else 999.0
        # 1. 整条命令仅执行裸 sleep（100% 空耗一轮 Agent Turn）
        if len(segments) == 1 and idx == 0:
            return f"检测到独立裸 `sleep` 命令 (`{cmd.strip()}`)"
        # 2. while/until 循环内的 sleep 轮询
        if has_while_loop:
            return f"检测到 Shell 循环 `sleep` 阻塞轮询 (`{cmd.strip()}`)"
        # 3. 复合命令中 >= 3 秒的长时间阻塞等待（放行 `server & sleep 0.5 && curl` 等亚秒/短探活缓冲）
        if secs is None or secs >= 3.0:
            return f"检测到长时间 `sleep` 阻塞等待 (`{cleaned}`)"

    return None


def main() -> None:
    try:
        raw_input = sys.stdin.read()
        if not raw_input.strip():
            print(json.dumps({"decision": "allow"}))
            return

        payload = json.loads(raw_input)
        args = (payload.get("toolCall") or {}).get("args") or {}
        cmd = args.get("CommandLine") or args.get("commandLine") or ""
        if not isinstance(cmd, str) or "sleep" not in cmd:
            print(json.dumps({"decision": "allow"}))
            return

        violation = detect_sleep_violation(cmd)
        if violation:
            reason = (
                f"【终端反模式门禁拦截】{violation}，已阻断执行！\n\n"
                "工程效率红线：\n"
                "1. 严禁使用裸 `sleep` 或 `while ... sleep` 轮询后台任务——这会白白空耗 Agent 轮次与上下文开销；\n"
                "2. 等待后台命令完成请直接结束当前轮次（系统会在任务结束或达 `NotificationTimeoutSeconds` 时自动唤醒你），"
                "或使用 `schedule` 定时器工具；\n"
                "3. 若确属本地守护进程拉起后的必要探活延迟，请控制在 `< 3s`（如 `sleep 0.5`）或显式附加 `# bypass-sleep`。"
            )
            print(json.dumps({"decision": "deny", "reason": reason}, ensure_ascii=False))
            return

        print(json.dumps({"decision": "allow"}))
    except (json.JSONDecodeError, OSError, TypeError, ValueError, KeyError):
        print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
