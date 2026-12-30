#!/usr/bin/env python3
# ==============================================================================
# Ruminate 历史会话挖矿提取器 (Antigravity transcript.jsonl Miner)
# 作用: 流式扫描本地会话日志 (~/.gemini/antigravity/brain/*/.system_generated/logs/transcript.jsonl)，
#       自动提取用户直接输入的纠偏指令、规则痛点与高频工作流诉求，过滤单键确认噪音，
#       供 skill-manager 跨会话识别“重复 >= 2 次”的工程模式并优先转化为硬门禁钩子或技能规范。
# ==============================================================================
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Final

USER_REQ_RE: Final[re.Pattern[str]] = re.compile(
    r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", re.DOTALL
)
ACTIVE_DOC_RE: Final[re.Pattern[str]] = re.compile(
    r"Active Document:\s*([^\n(]+)"
)
TRIVIAL_ACKS: Final[frozenset[str]] = frozenset({
    "1", "2", "a", "b", "c", "ok", "yes", "y", "好", "好的", "干", "开干", "继续", "行", "可以", "确认",
})
CORRECTION_SIGNAL_RE: Final[re.Pattern[str]] = re.compile(
    r"(不要|别再|严禁|禁止|缺少|漏了|不对|错了|偶尔会|为什么|怎么还|约束|规范|重新整理|不合规范|没有查找|报错|不应该|痛点|根源优化|吸纳|提炼)",
    re.IGNORECASE,
)


@dataclass
class UserTurn:
    step_index: int
    created_at: str
    text: str
    active_doc: str
    is_correction_signal: bool


@dataclass
class SessionSummary:
    conv_id: str
    updated_at: float
    turns: list[UserTurn] = field(default_factory=list)

    @property
    def signal_count(self) -> int:
        return sum(1 for t in self.turns if t.is_correction_signal)


def extract_session(transcript_path: Path) -> SessionSummary | None:
    """流式逐行解析单个 transcript.jsonl，杜绝超大会话日志一次性读入内存导致 OOM。"""
    try:
        stat = transcript_path.stat()
    except OSError:
        return None

    conv_id = transcript_path.parents[2].name
    turns: list[UserTurn] = []

    try:
        with transcript_path.open("r", encoding="utf-8", errors="replace") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or '"USER_INPUT"' not in line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if obj.get("type") != "USER_INPUT" or obj.get("source") != "USER_EXPLICIT":
                    continue

                content = str(obj.get("content") or "")
                req_match = USER_REQ_RE.search(content)
                user_text = (req_match.group(1) if req_match else content).strip()
                if not user_text or user_text.lower() in TRIVIAL_ACKS:
                    continue

                doc_match = ACTIVE_DOC_RE.search(content)
                active_doc = doc_match.group(1).strip() if doc_match else ""
                is_sig = bool(CORRECTION_SIGNAL_RE.search(user_text))

                turns.append(
                    UserTurn(
                        step_index=int(obj.get("step_index") or 0),
                        created_at=str(obj.get("created_at") or ""),
                        text=user_text,
                        active_doc=active_doc,
                        is_correction_signal=is_sig,
                    )
                )
    except OSError:
        return None

    if not turns:
        return None
    return SessionSummary(conv_id=conv_id, updated_at=stat.st_mtime, turns=turns)


def render_markdown(sessions: list[SessionSummary], signals_only: bool) -> str:
    total_turns = sum(len(s.turns) for s in sessions)
    total_signals = sum(s.signal_count for s in sessions)
    lines: list[str] = [
        "# Ruminate 历史会话纠偏与模式挖矿摘要",
        "",
        f"- 扫描有效会话数：`{len(sessions)}` | 有效用户指令数：`{total_turns}` | 纠偏/规范信号命中数：`{total_signals}`",
        "- 提纯准则：仅提炼**跨会话重复出现 (>= 2 次)** 的摩擦或明确的事实纠偏；**能转化为 PreToolUse Hook / Lint / 单测的优先编码进结构**，不堆砌散文。",
        "",
    ]

    for sess in sessions:
        shown_turns = [t for t in sess.turns if t.is_correction_signal] if signals_only else sess.turns
        if not shown_turns:
            continue
        dt_str = datetime.fromtimestamp(sess.updated_at, tz=timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")
        lines.append(f"## 会话 `{sess.conv_id}` (最后活跃: {dt_str}, 纠偏信号: {sess.signal_count})")
        for t in shown_turns:
            tag = "🚨 **[SIGNAL]** " if t.is_correction_signal else ""
            ctx_note = f" *(上下文: `{Path(t.active_doc).name}`)*" if t.active_doc else ""
            compact = " ".join(t.text.splitlines())
            if len(compact) > 260:
                compact = compact[:260] + " ..."
            lines.append(f"- [Step {t.step_index}]{ctx_note} {tag}{compact}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ruminate: 挖掘本地 Antigravity 历史会话中的用户纠偏与技能演进信号")
    parser.add_argument(
        "--brain-dir",
        type=Path,
        default=Path.home() / ".gemini" / "antigravity" / "brain",
        help="Antigravity brain 会话根目录 (默认: ~/.gemini/antigravity/brain)",
    )
    parser.add_argument("--days", type=int, default=30, help="仅扫描最近 N 天内活跃的会话 (默认: 30，0 表示不限)")
    parser.add_argument("--limit", type=int, default=25, help="最多纳入最新 N 个会话 (默认: 25)")
    parser.add_argument("--signals-only", action="store_true", help="仅输出命中纠偏/规范关键词的高信号指令")
    parser.add_argument("--output", type=Path, default=None, help="可选：输出 Markdown 报告文件路径（默认打印至 stdout）")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    brain_dir: Path = args.brain_dir.expanduser()
    if not brain_dir.is_dir():
        print(f"Error: brain directory not found: {brain_dir}", file=sys.stderr)
        return 2

    cutoff_ts = 0.0
    if args.days > 0:
        cutoff_ts = (datetime.now(tz=timezone.utc) - timedelta(days=args.days)).timestamp()

    candidates: list[tuple[float, Path]] = []
    for entry in brain_dir.iterdir():
        if not entry.is_dir() or entry.is_symlink():
            continue
        tp = entry / ".system_generated" / "logs" / "transcript.jsonl"
        try:
            if tp.is_file():
                mtime = tp.stat().st_mtime
                if mtime >= cutoff_ts:
                    candidates.append((mtime, tp))
        except OSError:
            continue

    candidates.sort(key=lambda item: item[0], reverse=True)
    if args.limit > 0:
        candidates = candidates[: args.limit]

    sessions: list[SessionSummary] = []
    for _, tp in candidates:
        summary = extract_session(tp)
        if summary is not None:
            sessions.append(summary)

    report = render_markdown(sessions, signals_only=args.signals_only)
    if args.output is not None:
        out_path = args.output.expanduser()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report, encoding="utf-8")
    else:
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
