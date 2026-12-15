"""Общие функции для хуков flow-core: поиск и чтение STATE.md."""
import json
import os
import re
import sys
from pathlib import Path

FLOWS = ("devflow", "gameflow")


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
