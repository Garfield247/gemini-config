#!/usr/bin/env python3
# ==============================================================================
# 工作区技术栈自动嗅探与技能路由钩子 (SessionStart)
# 作用: 在新会话启动时极速扫描工作区特征文件 (go.mod / pyproject.toml / package.json 等)，
#       动态注入轻量 systemMessage 路由指针，确保用户即使只发简短业务指令而未提及技术栈，
#       Agent 也能在动刀前 100% 自动并行加载匹配的本地 SKILL.md。
# ==============================================================================
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Final

MAX_READ_BYTES: Final[int] = 65536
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
})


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
            if any(k in joined_py for k in ("curl_cffi", "playwright", "scrapy", "parsel", "beautifulsoup4")):
                add_skill("python-crawler")
            elif "httpx" in joined_py and "fastapi" not in joined_py:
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
            if '"vue"' in joined_pkg or '"nuxt"' in joined_pkg:
                add_skill("vue3")
            if '"react"' in joined_pkg or '"next"' in joined_pkg:
                add_skill("react-nextjs")
        elif has_file_with_suffix(dirs, ".html"):
            add_skill("frontend-vanilla")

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
        if not skills:
            print(json.dumps({"injectSteps": []}))
            return

        skills_csv = ", ".join(skills)
        routing_msg = (
            f"【工作区技术栈自动嗅探路由】检测到当前工作区物理特征关联以下本地专业技能：[{skills_csv}]。\n"
            "强制执行门禁：无需用户显式点名 Skill，凡本会话任务涉及上述对应语言/框架编码、SQL/缓存/MQ/容器变更、文档同步或 Git 操作，"
            "必须在读取目标业务文件的同一轮并行调用 read_file 加载对应技能的 SKILL.md；"
            "此外，排障修 Bug 任务自动叠加 systematic-debugging，技术方案设计自动叠加 technical-design，陌生大仓全局摸排自动叠加 codebase-reconnaissance。"
        )
        print(
            json.dumps(
                {
                    "injectSteps": [
                        {
                            "systemMessage": {
                                "systemMessage": routing_msg,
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
