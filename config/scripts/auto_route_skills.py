#!/usr/bin/env python3
# ==============================================================================
# 工作区技术栈自动嗅探与技能路由钩子 (SessionStart)
# 作用: 在新会话启动时极速扫描工作区特征文件 (go.mod / pyproject.toml / package.json 等)，
#       动态注入轻量 systemMessage 路由指针，确保用户即使只发简短业务指令而未提及技术栈，
#       Agent 也能在动刀前 100% 自动并行加载匹配的本地 SKILL.md。
# ==============================================================================
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Final

MAX_READ_BYTES: Final[int] = 65536
MAX_SYMBOL_FILE_BYTES: Final[int] = 32768
MAX_SYMBOL_FILES: Final[int] = 120
MAX_MAP_CHARS: Final[int] = 1000
MAX_SUBDIRS_SCAN: Final[int] = 30
IGNORED_DIRS: Final[frozenset[str]] = frozenset({
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    "node_modules",
    "vendor",
    ".venv",
    "venv",
    "env",
    "dist",
    "build",
    "target",
    "__pycache__",
    "antigravity",
    "antigravity-cli",
    "antigravity-ide",
    "tests",
    "test",
    "__tests__",
    "testdata",
    "mocks",
    "mock",
    "migrations",
})

SHARED_TOP_DIRS: Final[tuple[str, ...]] = ("pkg", "common", "utils", "util", "shared", "lib", "helpers")
SHARED_NESTED_DIRS: Final[tuple[str, ...]] = (
    "internal/pkg",
    "internal/common",
    "src/utils",
    "src/lib",
    "src/hooks",
    "src/composables",
    "src/components",
    "src/shared",
    "app/Common",
    "app/Utils",
)
SUPPORTED_SRC_EXTS: Final[frozenset[str]] = frozenset({
    ".go", ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".vue", ".php",
})
SKIP_FILE_SUFFIXES: Final[tuple[str, ...]] = (
    "_test.go", "_test.py", ".test.ts", ".test.tsx", ".test.js", ".test.jsx",
    ".spec.ts", ".spec.tsx", ".spec.js", ".spec.jsx", ".pb.go", ".gen.go", ".d.ts", ".min.js",
)

GO_EXPORT_RE: Final[re.Pattern[str]] = re.compile(
    r"^(?:func\s+(?:\([^)]+\)\s*)?|type\s+)([A-Z]\w*)", re.MULTILINE
)
PY_ALL_RE: Final[re.Pattern[str]] = re.compile(r"__all__\s*=\s*[\[\(]([^\]\)]+)[\]\)]", re.DOTALL)
PY_QUOTED_IDENT_RE: Final[re.Pattern[str]] = re.compile(r"['\"]([A-Za-z]\w*)['\"]")
PY_DEF_RE: Final[re.Pattern[str]] = re.compile(r"^(?:async\s+def|def|class)\s+([A-Za-z]\w*)", re.MULTILINE)
JS_EXPORT_RE: Final[re.Pattern[str]] = re.compile(
    r"^export\s+(?:default\s+)?(?:async\s+)?(?:function\*?|class|const|let|type|interface|enum)\s+([A-Za-z_$]\w*)",
    re.MULTILINE,
)
PHP_EXPORT_RE: Final[re.Pattern[str]] = re.compile(
    r"^\s*(?:final\s+|abstract\s+)?(?:class|interface|trait|enum)\s+([A-Z]\w*)"
    r"|^\s*public\s+static\s+function\s+([A-Za-z]\w*)",
    re.MULTILINE,
)


def read_text_head(path: Path) -> str:
    """限长读取配置文件头部文本并转小写，防止超大异常文件阻塞会话启动。"""
    try:
        if not path.is_file():
            return ""
        with path.open("rb") as f:
            return f.read(MAX_READ_BYTES).decode("utf-8", errors="ignore").lower()
    except OSError:
        return ""


def collect_candidate_dirs(root: Path) -> list[Path]:
    """收集根目录及受控数量的一级业务子目录，兼容前后端分离或微服务 Monorepo 布局。"""
    if not root.is_dir():
        return []
    dirs: list[Path] = [root]
    try:
        count = 0
        for entry in sorted(root.iterdir()):
            if count >= MAX_SUBDIRS_SCAN:
                break
            if not entry.is_dir() or entry.name.startswith(".") or entry.name in IGNORED_DIRS:
                continue
            dirs.append(entry)
            count += 1
    except OSError:
        pass
    return dirs


def has_file_with_suffix(dirs: list[Path], suffix: str) -> bool:
    """仅在候选目录单层检测指定后缀文件，杜绝深层递归引发磁盘 I/O 抖动。"""
    for d in dirs:
        try:
            for entry in d.iterdir():
                if entry.is_file() and entry.name.endswith(suffix):
                    return True
        except OSError:
            continue
    return False


def detect_workspace_skills(workspace_roots: list[Path]) -> list[str]:
    """根据物理文件与依赖特征推导当前工作区关联的本地 Skill 清单（保持优先级顺序）。"""
    matched: list[str] = []

    def add_skill(name: str) -> None:
        if name not in matched:
            matched.append(name)

    for root in workspace_roots:
        if not root.is_dir():
            continue

        # 特殊工作区：Agent 全局配置与技能库自身
        if (root / "GEMINI.md").is_file() and (root / "config" / "skills").is_dir():
            add_skill("skill-manager")
            add_skill("project-documentation")

        dirs = collect_candidate_dirs(root)

        # 1. Go 生态嗅探
        go_mod_texts = [read_text_head(d / "go.mod") for d in dirs if (d / "go.mod").is_file()]
        if go_mod_texts or has_file_with_suffix(dirs, ".go"):
            add_skill("golang-base")
            joined_go = "\n".join(go_mod_texts)
            if "go-zero" in joined_go or has_file_with_suffix(dirs, ".api"):
                add_skill("go-zero-development")
            if any(k in joined_go for k in ("gorm", "sqlx", "go-sql-driver/mysql", "entgo.io/ent")):
                add_skill("mysql-mastery")
            if any(k in joined_go for k in ("go-redis", "redigo", "go-zero")):
                add_skill("redis-mastery")
            if any(k in joined_go for k in ("amqp091-go", "streadway/amqp")):
                add_skill("rabbitmq-mastery")

        # 2. Python 生态嗅探
        py_dep_files = ("pyproject.toml", "requirements.txt", "Pipfile")
        py_texts = [
            read_text_head(d / fname)
            for d in dirs
            for fname in py_dep_files
            if (d / fname).is_file()
        ]
        if py_texts or has_file_with_suffix(dirs, ".py"):
            add_skill("python-base")
            joined_py = "\n".join(py_texts)
            if any(k in joined_py for k in ("fastapi", "starlette", "uvicorn")):
                add_skill("python-fastapi")
            if (
                any(k in joined_py for k in ("curl_cffi", "playwright", "scrapy", "parsel", "beautifulsoup4"))
                or ("httpx" in joined_py and "fastapi" not in joined_py)
            ):
                add_skill("python-crawler")
            if any(k in joined_py for k in ("typer", "click", "rich")) or (root / "scripts").is_dir():
                add_skill("python-scripting")
            if any(k in joined_py for k in ("sqlalchemy", "aiomysql", "pymysql", "asyncmy", "tortoise-orm")):
                add_skill("mysql-mastery")
            if "redis" in joined_py:
                add_skill("redis-mastery")
            if any(k in joined_py for k in ("aio-pika", "pika", "kombu", "celery")):
                add_skill("rabbitmq-mastery")

        # 3. PHP / Hyperf 生态嗅探
        php_texts = [read_text_head(d / "composer.json") for d in dirs if (d / "composer.json").is_file()]
        if php_texts:
            joined_php = "\n".join(php_texts)
            if "hyperf" in joined_php:
                add_skill("hyperf-framework")
            if any(k in joined_php for k in ("database", "db-connection", "pdo")):
                add_skill("mysql-mastery")
            if "redis" in joined_php:
                add_skill("redis-mastery")
            if "amqp" in joined_php:
                add_skill("rabbitmq-mastery")

        # 4. 前端生态嗅探
        pkg_texts = [read_text_head(d / "package.json") for d in dirs if (d / "package.json").is_file()]
        if pkg_texts:
            joined_pkg = "\n".join(pkg_texts)
            has_vue = '"vue"' in joined_pkg or '"nuxt"' in joined_pkg
            has_react = '"react"' in joined_pkg or '"next"' in joined_pkg
            has_ui_stack = any(
                k in joined_pkg
                for k in ("tailwind", "radix-ui", "arco-design", "element-plus", "ant-design", "shadcn")
            )
            if has_vue:
                add_skill("vue3")
            if has_react:
                add_skill("react-nextjs")
            if has_vue or has_react or has_ui_stack:
                add_skill("ui-layout")
        elif has_file_with_suffix(dirs, ".html"):
            add_skill("frontend-vanilla")
            add_skill("ui-layout")

        # 5. 容器化特征嗅探
        docker_files = ("Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml")
        if any((d / fname).is_file() for d in dirs for fname in docker_files):
            add_skill("docker-mastery")

        # 6. 持久知识库与版本控制特征嗅探
        if (root / "project_wiki").is_dir() or (root / "docs").is_dir():
            add_skill("project-documentation")
        if (root / ".git").exists():
            add_skill("git-workflow-mastery")

    return matched


def _extract_symbols(path: Path, text: str) -> list[str]:
    """按语言提取单文件公开导出的顶层函数、类型或组件名（过滤私有实现）。"""
    ext = path.suffix.lower()
    raw: list[str] = []
    if ext == ".go":
        raw = GO_EXPORT_RE.findall(text)
    elif ext == ".py":
        all_match = PY_ALL_RE.search(text)
        if all_match:
            raw = PY_QUOTED_IDENT_RE.findall(all_match.group(1))
        else:
            raw = PY_DEF_RE.findall(text)
    elif ext in (".ts", ".tsx", ".js", ".jsx", ".mjs"):
        raw = JS_EXPORT_RE.findall(text)
    elif ext == ".vue":
        if path.stem.lower() != "index":
            raw = [path.stem]
    elif ext == ".php":
        for cls_name, fn_name in PHP_EXPORT_RE.findall(text):
            ident = cls_name or fn_name
            if ident and not ident.startswith("__"):
                raw.append(ident)

    deduped: list[str] = []
    for name in raw:
        if not name.startswith("_") and name not in deduped:
            deduped.append(name)
    return deduped


def _walk_shared_files(base_dir: Path, limit: int) -> list[Path]:
    """受控深度收集共享目录内的源码文件，跳过软链与测试桩防止 I/O 膨胀。"""
    collected: list[Path] = []

    def _walk(curr: Path, depth: int) -> None:
        if depth > 4 or len(collected) >= limit:
            return
        try:
            entries = sorted(curr.iterdir(), key=lambda p: p.name)
        except OSError:
            return
        for entry in entries:
            if len(collected) >= limit:
                return
            if entry.is_symlink() or entry.name.startswith("."):
                continue
            if entry.is_dir():
                if entry.name not in IGNORED_DIRS:
                    _walk(entry, depth + 1)
            elif entry.is_file():
                lower_name = entry.name.lower()
                if (
                    entry.suffix.lower() in SUPPORTED_SRC_EXTS
                    and not lower_name.startswith("test_")
                    and not lower_name.endswith(SKIP_FILE_SUFFIXES)
                ):
                    collected.append(entry)

    _walk(base_dir, 0)
    return collected


def build_shared_symbol_map(workspace_roots: list[Path]) -> str:
    """扫描工作区公共复用层（pkg/common/utils/components/hooks），生成紧凑导出符号快照。"""
    shared_roots: list[tuple[Path, Path]] = []
    seen_dirs: set[Path] = set()

    for root in workspace_roots:
        if not root.is_dir():
            continue
        # Agent 全局配置仓自身无需生成业务复用快照
        if (root / "GEMINI.md").is_file() and (root / "config" / "skills").is_dir():
            continue
        for candidate in collect_candidate_dirs(root):
            for rel in (*SHARED_NESTED_DIRS, *SHARED_TOP_DIRS):
                target = candidate / rel
                if not target.is_dir() or target.is_symlink():
                    continue
                # 防止已收录父目录（如 pkg）与子目录重复扫描，同时避免嵌套路径被外层遮蔽
                try:
                    resolved = target.resolve()
                except OSError:
                    continue
                if any(resolved == prev or prev in resolved.parents for prev in seen_dirs):
                    continue
                seen_dirs.add(resolved)
                shared_roots.append((root, target))

    if not shared_roots:
        return ""

    src_files: list[tuple[Path, Path]] = []
    for root, sdir in shared_roots:
        remaining = MAX_SYMBOL_FILES - len(src_files)
        if remaining <= 0:
            break
        for fpath in _walk_shared_files(sdir, remaining):
            src_files.append((root, fpath))

    # 工具箱 (*x / util / helper) 与 hooks/components 优先占用字符预算
    priority_re = re.compile(r"(util|helper|[a-z]+x\b|xhttp\b|hook|composable|component|errorx)", re.IGNORECASE)
    src_files.sort(
        key=lambda item: (
            0 if priority_re.search(item[1].as_posix()) else 1,
            item[1].as_posix(),
        )
    )

    grouped: dict[str, list[str]] = {}
    for root, fpath in src_files:
        try:
            with fpath.open("rb") as f:
                content = f.read(MAX_SYMBOL_FILE_BYTES).decode("utf-8", errors="ignore")
        except OSError:
            continue
        symbols = _extract_symbols(fpath, content)
        if not symbols:
            continue

        try:
            rel_path = fpath.relative_to(root).as_posix()
            rel_dir = fpath.parent.relative_to(root).as_posix()
        except ValueError:
            continue

        # Go 包与 Vue 组件目录按包/目录聚合；Python/TS/PHP 工具文件保留模块名以便精确导入
        ext = fpath.suffix.lower()
        if ext in (".go", ".vue") or fpath.stem in ("__init__", "index"):
            key = rel_dir
        else:
            key = rel_path

        bucket = grouped.setdefault(key, [])
        for sym in symbols[:6]:
            if sym not in bucket and len(bucket) < 12:
                bucket.append(sym)

    if not grouped:
        return ""

    entries: list[str] = []
    used_chars = 0
    omitted = 0
    for key, syms in grouped.items():
        item_str = f"{key}: {', '.join(syms)}"
        if used_chars + len(item_str) + 3 > MAX_MAP_CHARS:
            omitted += 1
            continue
        entries.append(item_str)
        used_chars += len(item_str) + 3

    if not entries:
        return ""

    suffix = f" (+{omitted} more)" if omitted > 0 else ""
    return (
        "【存量公共复用资产快照】新增工具函数或通用组件前必须优先复用以下存量导出符号"
        f"（按需 read_file 查签名，严禁重复造轮子）：{' | '.join(entries)}{suffix}"
    )


def main() -> None:
    try:
        raw_input = sys.stdin.read()
        if not raw_input.strip():
            print(json.dumps({"injectSteps": []}))
            return

        payload = json.loads(raw_input)
        raw_paths = payload.get("workspacePaths") or []
        cwd = payload.get("cwd")
        if not raw_paths and isinstance(cwd, str) and cwd.strip():
            raw_paths = [cwd]

        roots = [Path(p).expanduser() for p in raw_paths if isinstance(p, str) and p.strip()]
        skills = detect_workspace_skills(roots)
        symbol_map = build_shared_symbol_map(roots)
        if not skills and not symbol_map:
            print(json.dumps({"injectSteps": []}))
            return

        msg_parts: list[str] = []
        if skills:
            skills_csv = ", ".join(skills)
            msg_parts.append(
                f"【工作区技能自动路由】匹配技术栈技能：[{skills_csv}]"
                "（意图叠加：排障->systematic-debugging | 设计->technical-design | 审查/体检/技术债->code-review | 摸底/讲解->codebase-reconnaissance）。\n"
                "门禁：动刀或评审前，必须在读取目标源码同轮并行 read_file 加载对应 SKILL.md。"
            )
        if symbol_map:
            msg_parts.append(symbol_map)

        print(
            json.dumps(
                {
                    "injectSteps": [
                        {
                            "systemMessage": {
                                "systemMessage": "\n".join(msg_parts),
                            }
                        }
                    ]
                },
                ensure_ascii=False,
            )
        )
    except (json.JSONDecodeError, OSError):
        # NOTE: Lifecycle Hook 协议规定非致命解析错误必须输出合法空结构放行，严禁阻塞会话初始化
        print(json.dumps({"injectSteps": []}))


if __name__ == "__main__":
    main()
