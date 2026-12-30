#!/usr/bin/env python3
# ==============================================================================
# 前端 UI 规范硬门禁 (PreToolUse: write_file / edit_file)
# 作用: 拦截往 *.tsx / *.jsx / *.vue 组件写入以下两类破坏主站一致性的低级返工源：
#       1. 在业务组件代码/模板中混入 Unicode Emoji 充当 UI 图标（强制用矢量图标库）；
#       2. 混入浏览器原生 <input type="date|datetime-local|time|..."> 或 window.alert/confirm/prompt。
# ==============================================================================
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Final

FRONTEND_EXTS: Final[frozenset[str]] = frozenset({".tsx", ".jsx", ".vue"})
SKIP_TEST_SUFFIXES: Final[tuple[str, ...]] = (
    ".test.tsx",
    ".test.jsx",
    ".spec.tsx",
    ".spec.jsx",
    ".stories.tsx",
    ".stories.jsx",
)
BYPASS_RE: Final[re.Pattern[str]] = re.compile(
    r"(?://|<!--)\s*(?:nolint:ui-guard|NOTE:\s*bypass-ui-guard)", re.IGNORECASE
)
# 覆盖主流 Emoji 图标区间与修饰符号（与中文汉字 U+4E00-U+9FFF、全角标点完全隔离）
EMOJI_RE: Final[re.Pattern[str]] = re.compile(
    r"[\U0001F300-\U0001FAFF\u2600-\u27BF]"
)
NATIVE_DATE_INPUT_RE: Final[re.Pattern[str]] = re.compile(
    r"""<input\b[^>]*\btype\s*=\s*["'](?:date|datetime-local|time|month|week)["']""",
    re.IGNORECASE,
)
NATIVE_DIALOG_RE: Final[re.Pattern[str]] = re.compile(
    r"""\bwindow\.(?:alert|confirm|prompt)\s*\("""
)


def _extract_target_file(args: dict) -> str:
    for key in ("Path", "path", "TargetFile", "targetFile"):
        val = args.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def _extract_write_chunks(args: dict) -> list[str]:
    chunks: list[str] = []
    for key in (
        "Content",
        "content",
        "Replacement",
        "replacement",
        "CodeContent",
        "codeContent",
        "ReplacementContent",
        "replacementContent",
    ):
        val = args.get(key)
        if isinstance(val, str) and val:
            chunks.append(val)

    for list_key, item_key in (
        ("Edits", "Replacement"),
        ("edits", "replacement"),
        ("ReplacementChunks", "ReplacementContent"),
        ("replacementChunks", "replacementContent"),
    ):
        items = args.get(list_key)
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    sub = item.get(item_key)
                    if isinstance(sub, str) and sub:
                        chunks.append(sub)
    return chunks


def _is_comment_only_line(trimmed: str) -> bool:
    return trimmed.startswith(("//", "/*", "*", "<!--"))


def find_ui_violations(chunk: str) -> list[str]:
    if BYPASS_RE.search(chunk):
        return []

    violations: list[str] = []
    in_block_comment = False
    in_html_comment = False

    for line_no, raw_line in enumerate(chunk.splitlines(), start=1):
        trimmed = raw_line.strip()
        if not trimmed:
            continue

        if in_block_comment:
            if "*/" in trimmed:
                in_block_comment = False
            continue
        if in_html_comment:
            if "-->" in trimmed:
                in_html_comment = False
            continue

        if trimmed.startswith("/*") and "*/" not in trimmed:
            in_block_comment = True
            continue
        if trimmed.startswith("<!--") and "-->" not in trimmed:
            in_html_comment = True
            continue
        if _is_comment_only_line(trimmed):
            continue

        # 剥离行尾注释再检查
        code_part = re.split(r"\s(?://|/\*|<!--)", trimmed, maxsplit=1)[0]

        emoji_hits = EMOJI_RE.findall(code_part)
        if emoji_hits:
            uniq = "".join(dict.fromkeys(emoji_hits))
            violations.append(f"Line {line_no} [Emoji图标={uniq}]: {trimmed[:100]}")
            continue

        if NATIVE_DATE_INPUT_RE.search(code_part):
            violations.append(f"Line {line_no} [原生日期控件]: {trimmed[:100]}")
            continue

        if NATIVE_DIALOG_RE.search(code_part):
            violations.append(f"Line {line_no} [原生alert/confirm]: {trimmed[:100]}")

    return violations


def main() -> None:
    try:
        raw_input = sys.stdin.read()
        if not raw_input.strip():
            print(json.dumps({"decision": "allow"}))
            return

        payload = json.loads(raw_input)
        args = (payload.get("toolCall") or {}).get("args") or {}
        target_file = _extract_target_file(args)
        if not target_file:
            print(json.dumps({"decision": "allow"}))
            return

        p = Path(target_file)
        lower_name = p.name.lower()
        if p.suffix.lower() not in FRONTEND_EXTS or lower_name.endswith(SKIP_TEST_SUFFIXES):
            print(json.dumps({"decision": "allow"}))
            return

        chunks = _extract_write_chunks(args)
        if not chunks:
            print(json.dumps({"decision": "allow"}))
            return

        all_violations: list[str] = []
        for idx, chunk in enumerate(chunks, start=1):
            found = find_ui_violations(chunk)
            if found:
                prefix = f"[Edit #{idx}] " if len(chunks) > 1 else ""
                all_violations.extend(f"{prefix}{item}" for item in found)

        if all_violations:
            sample = "\n".join(all_violations[:6])
            more = f"\n...（另有 {len(all_violations) - 6} 处未列出）" if len(all_violations) > 6 else ""
            reason = (
                f"【前端 UI 控件与图标一致性门禁拦截】检测到拟写入 `{target_file}` 包含破坏设计体系统一性的元素：\n"
                f"{sample}{more}\n\n"
                "根据 `ui-layout` 排版规范：\n"
                "1. 严禁在 UI 界面中使用 Unicode Emoji 充当按钮或状态图标，请改用项目既定矢量图标库（如 `lucide-react` / `lucide-vue-next` / 组件库内置图标）；\n"
                "2. 严禁混用浏览器原生 `<input type=\"date|...\">` 或 `window.alert/confirm`，请复用主站日期选择器与弹窗组件；\n"
                "3. 若确属业务展示文案所需表情（非 UI 图标），请在该片段中标注 `// nolint:ui-guard` 豁免。"
            )
            print(json.dumps({"decision": "deny", "reason": reason}, ensure_ascii=False))
            return

        print(json.dumps({"decision": "allow"}))
    except (json.JSONDecodeError, OSError, TypeError, ValueError, KeyError):
        print(json.dumps({"decision": "allow"}))


if __name__ == "__main__":
    main()
