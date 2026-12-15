"""Общие функции для хуков flow-core: поиск и чтение STATE.md."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

FLOWS = ("devflow", "gameflow")

# Файлы агентской работы: живут только на машине разработчика, в git не попадают.
# Тот же список в скилле flow-core:local-files. Каталоги заканчиваются на "/".
LOCAL_ONLY = (
    "CLAUDE.md",
    "CLAUDE.local.md",
    "AGENTS.md",
    ".claude/",
    ".mcp.json",
    "docs/devflow/",
    "docs/gameflow/",
)


def is_local_only(rel_path: str) -> bool:
    """True, если путь относительно корня репозитория попадает в LOCAL_ONLY."""
    rel = (rel_path or "").strip().strip("'\"").replace("\\", "/")
    while rel.startswith("./"):
        rel = rel[2:]
    rel = rel.rstrip("/").lower()
    for item in LOCAL_ONLY:
        name = item.rstrip("/").lower()
        if rel == name or (item.endswith("/") and rel.startswith(name + "/")):
            return True
    return False


def read_input() -> dict:
    try:
        return json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return {}


def project_dir(data: dict) -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd())


def find_state(root: Path, flow: str | None = None):
    """Возвращает (flow, путь) первого найденного STATE.md или (None, None)."""
    for name in ((flow,) if flow else FLOWS):
        path = root / "docs" / name / "STATE.md"
        if path.is_file():
            return name, path
    return None, None


def front_matter(path: Path) -> dict:
    """Простой разбор верхнего блока YAML: только ключи верхнего уровня вида key: value."""
    text = path.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    result: dict = {}
    if not match:
        return result
    for line in match.group(1).splitlines():
        m = re.match(r"^([A-Za-z_][\w]*):\s*(.*?)\s*$", line)
        if m:
            result[m.group(1)] = m.group(2)
    return result


def git_names(root: Path, *args: str, nul: bool = True) -> list[str]:
    """Имена файлов из вывода git-команды; пустой список, если git нет или команда упала."""
    git = shutil.which("git")
    if not git:
        return []
    cmd = [git, "-c", "core.quotepath=off", args[0], *(["-z"] if nul else []), *args[1:]]
    try:
        proc = subprocess.run(cmd, cwd=root, capture_output=True, timeout=5)
    except (subprocess.TimeoutExpired, OSError):
        return []
    if proc.returncode != 0:
        return []
    out = proc.stdout.decode("utf-8", "replace")
    return [n for n in (out.split("\0") if nul else out.splitlines()) if n]
