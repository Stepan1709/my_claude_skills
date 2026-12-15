"""PostToolUse: после правки .gd файла отформатировать его gdformat и вернуть ошибки gdlint.

Работает, только если в проекте есть docs/gameflow/STATE.md и gdtoolkit есть в PATH.
Ничего не устанавливает.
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
    if not (root / "docs" / "gameflow" / "STATE.md").is_file():
        return 0
    tool_input = data.get("tool_input") or {}
    file_path = tool_input.get("file_path") or ""
    if not file_path.endswith(".gd"):
        return 0
    path = Path(file_path)
    if not path.is_absolute():
        path = root / path
    if not path.is_file():
        return 0
    # Сторонние аддоны (gdUnit4 и др.) не трогаем
    if path.is_relative_to(root) and "addons" in path.relative_to(root).parts:
        return 0
    gdformat = shutil.which("gdformat")
    gdlint = shutil.which("gdlint")
    try:
        if gdformat:
            subprocess.run([gdformat, str(path)], cwd=root, timeout=30, capture_output=True)
        if gdlint:
            proc = subprocess.run([gdlint, str(path)], cwd=root, timeout=30,
                                  capture_output=True, text=True)
            if proc.returncode != 0:
                out = (proc.stdout + proc.stderr).strip().splitlines()[-30:]
                print("gdlint нашёл ошибки после правки:\n" + "\n".join(out), file=sys.stderr)
                return 2
    except (subprocess.TimeoutExpired, OSError):
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
