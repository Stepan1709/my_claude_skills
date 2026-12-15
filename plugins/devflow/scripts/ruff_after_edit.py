"""PostToolUse: после правки .py файла отформатировать его ruff и вернуть оставшиеся ошибки линта.

Работает, только если в проекте есть docs/devflow/STATE.md и ruff доступен
(в .venv проекта или в PATH). Ничего не устанавливает.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd())
    if not (root / "docs" / "devflow" / "STATE.md").is_file():
        return 0
    tool_input = data.get("tool_input") or {}
    file_path = tool_input.get("file_path") or tool_input.get("path") or ""
    if not file_path.endswith(".py"):
        return 0
    path = Path(file_path)
    if not path.is_absolute():
        path = root / path
    if not path.is_file():
        return 0
    venv_ruff = next((p for p in (root / ".venv" / "bin" / "ruff",
                                  root / ".venv" / "Scripts" / "ruff.exe") if p.is_file()), None)
    ruff = str(venv_ruff) if venv_ruff else shutil.which("ruff")
    if not ruff:
        return 0
    try:
        subprocess.run([ruff, "format", "--quiet", str(path)], cwd=root, timeout=30,
                       capture_output=True)
        proc = subprocess.run([ruff, "check", "--fix", "--quiet", str(path)], cwd=root,
                              timeout=30, capture_output=True, text=True)
    except (subprocess.TimeoutExpired, OSError):
        return 0
    if proc.returncode != 0:
        out = (proc.stdout + proc.stderr).strip().splitlines()[-30:]
        print("ruff нашёл ошибки после правки:\n" + "\n".join(out), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
