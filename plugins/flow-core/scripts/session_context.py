"""SessionStart: если в проекте идёт devflow или gameflow, напомнить Claude о фазе."""
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
from flow_state import find_state, front_matter, project_dir, read_input  # noqa: E402


def main() -> int:
    data = read_input()
    root = project_dir(data)
    flow, path = find_state(root)
    if not path:
        return 0
    fm = front_matter(path)
    phase = fm.get("phase", "?")
    name = fm.get("phase_name", "")
    print(
        f"В этом проекте идёт {flow}: фаза {phase} {name}. "
        f"Перед работой по проекту прочитай {path.relative_to(root)} "
        f"и продолжай по скиллу {flow}:start. Шлюзы проходит только человек."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
