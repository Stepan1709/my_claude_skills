"""SessionStart: если в проекте идёт devflow или gameflow, напомнить Claude о фазе
и проверить, что файлы агентской работы не попадут в git."""
from __future__ import annotations

import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
from flow_state import (  # noqa: E402
    LOCAL_ONLY,
    find_state,
    front_matter,
    git_names,
    project_dir,
    read_input,
)


def main() -> int:
    data = read_input()
    root = project_dir(data)
    flow, path = find_state(root)
    if not path:
        return 0
    fm = front_matter(path)
    phase = fm.get("phase", "?")
    name = fm.get("phase_name", "")
    lines = [
        f"В этом проекте идёт {flow}: фаза {phase} {name}. "
        f"Перед работой по проекту прочитай {path.relative_to(root).as_posix()} "
        f"и продолжай по скиллу {flow}:start. Шлюзы проходит только человек."
    ]
    if (root / ".git").exists():
        ignored = git_names(root, "check-ignore", "--no-index", "CLAUDE.md", f"docs/{flow}/STATE.md",
                            nul=False)
        if len(ignored) < 2:
            lines.append(
                "Файлы агентской работы не исключены из git. До любого коммита выполни шаг 1 "
                "скилла flow-core:local-files (.git/info/exclude)."
            )
        tracked = git_names(root, "ls-files", "--", *(p.rstrip("/") for p in LOCAL_ONLY))
        if tracked:
            shown = ", ".join(tracked[:5]) + (" и другие" if len(tracked) > 5 else "")
            lines.append(
                f"Git отслеживает файлы агентской работы: {shown}. Покажи это человеку и предложи "
                "шаг 2 скилла flow-core:local-files. Без его «да» ничего не меняй."
            )
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
