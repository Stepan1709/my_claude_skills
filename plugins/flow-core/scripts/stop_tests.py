"""Stop: в фазе реализации прогнать быстрые тесты перед тем, как Claude закончит ответ.

Срабатывает, только если в STATE.md phase равна фазе реализации (devflow 4, gameflow 5)
и stop_tests не равно off. При падении возвращает 2, и Claude продолжает чинить.
Повторный запуск в той же цепочке (stop_hook_active) не блокирует, чтобы не было петли.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from flow_state import find_state, front_matter, project_dir, read_input  # noqa: E402

IMPLEMENT_PHASE = {"devflow": "4", "gameflow": "5"}


def test_command(flow: str, root) -> list[str] | None:
    if flow == "devflow":
        if not (root / "tests").is_dir():
            return None
        if shutil.which("uv") and (root / "uv.lock").is_file():
            return ["uv", "run", "--frozen", "pytest", "-x", "-q", "-m", "not integration and not slow"]
        if shutil.which("pytest"):
            return ["pytest", "-x", "-q", "-m", "not integration and not slow"]
        return None
    if flow == "gameflow":
        script = root / "scripts" / "run_tests.sh"
        if not script.is_file():
            return None
        if os.name == "nt":
            # На Windows .sh запускается через bash из Git for Windows
            bash = shutil.which("bash")
            return [bash, script.as_posix()] if bash else None
        if os.access(script, os.X_OK):
            return [str(script)]
    return None


def main() -> int:
    data = read_input()
    if data.get("stop_hook_active"):
        return 0
    root = project_dir(data)
    flow, path = find_state(root)
    if not flow:
        return 0
    fm = front_matter(path)
    if fm.get("stop_tests", "on").lower() == "off":
        return 0
    if fm.get("phase") != IMPLEMENT_PHASE[flow]:
        return 0
    cmd = test_command(flow, root)
    if not cmd:
        return 0
    try:
        proc = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        print(f"[{flow}] тесты не уложились в 4 минуты, проверьте их вручную.", file=sys.stderr)
        return 0
    except OSError:
        return 0
    # pytest: 5 значит «тестов не найдено», это не ошибка
    if proc.returncode in (0, 5):
        return 0
    tail = "\n".join((proc.stdout + proc.stderr).strip().splitlines()[-40:])
    print(f"[{flow}] быстрые тесты падают, почините перед завершением:\n{tail}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
