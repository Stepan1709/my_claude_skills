"""PreToolUse для Bash: блокирует опасные команды в проектах под devflow/gameflow.

Действует, только если в проекте есть docs/devflow/STATE.md или docs/gameflow/STATE.md.
Отключить целиком: переменная окружения FLOW_GUARD=off в настройках Claude Code.
"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from flow_state import find_state, project_dir, read_input  # noqa: E402

RULES = [
    (r"\bgit\s+push\b[^;&|]*(\s--force\b|\s-f\b|\s--force-with-lease\b|\s\+\S)",
     "force-push запрещён. Это шлюз: попросите человека сделать это самому."),
    (r"\bgit\s+push\b[^;&|]*\s(origin\s+)?(HEAD:)?(main|master)(?=\s|$|;|&|\|)",
     "Прямой пуш в main/master запрещён. Откройте PR, мержит человек."),
    (r"\bgit\s+(branch\s+-D|reset\s+--hard\s+origin|clean\s+-[a-z]*f[a-z]*d)",
     "Необратимая git-операция. Это шлюз: спросите человека."),
    (r"\b(DROP\s+(DATABASE|SCHEMA|TABLE)|TRUNCATE\s+TABLE?)\b",
     "Удаление данных в БД. Это шлюз: покажите человеку команду и цель."),
    (r"\balembic\s+downgrade\s+base\b",
     "Откат всех миграций. Это шлюз: спросите человека."),
    (r"\b(terraform\s+destroy|docker\s+system\s+prune|kubectl\s+delete)\b",
     "Удаление инфраструктуры. Это шлюз: спросите человека."),
    (r"\b(gh\s+pr\s+merge|gh\s+release\s+create|butler\s+push)\b",
     "Мерж, релиз и публикация делает человек или делаются после его явного да. Попросите его."),
]

# Владелец репозитория запретил упоминать ИИ в коммитах, тегах, PR и релизах.
PUBLISH_RE = re.compile(r"\b(git\s+(commit|tag|merge)|gh\s+(pr|release)\s+(create|edit))\b", re.I)
AI_MARK_RE = re.compile(
    r"(co-authored-by:[^\n]*(claude|anthropic|\bai\b|gpt|copilot)"
    r"|noreply@anthropic\.com"
    r"|generated\s+(with|by)\s+\[?(claude|ai\b)"
    r"|claude\.(ai|com)/code"
    r"|\U0001F916)",
    re.I,
)
BRANCH_RE = re.compile(
    r"\bgit\s+(checkout\s+-[bB]|switch\s+-[cC]|branch(\s+-[mM])?)\s+(?P<name>[^\s;&|-][^\s;&|]*)", re.I)
BRANCH_AI_RE = re.compile(r"(claude|agent|\bbot\b|(^|[/_-])ai([/_-]|$))", re.I)
# Запрещена только запись автора, чтение без значения и --get разрешены
AUTHOR_RE = re.compile(
    r"\bgit\s+config\s+(--(global|local|system|replace-all)\s+)*user\.(name|email)\s+[^\s;&|]", re.I)


def ai_attribution(cmd: str) -> str | None:
    if PUBLISH_RE.search(cmd) and AI_MARK_RE.search(cmd):
        return "В коммитах, тегах, PR и релизах не должно быть упоминаний ИИ или Claude. Уберите эти строки и повторите."
    for m in BRANCH_RE.finditer(cmd):
        if BRANCH_AI_RE.search(m.group("name")):
            return "В имени ветки не должно быть упоминаний ИИ, Claude или агента. Выберите другое имя."
    if AUTHOR_RE.search(cmd):
        return "Автора коммитов (user.name, user.email) меняет только владелец репозитория."
    return None


RM_RE = re.compile(r"\brm\s+(-[a-zA-Z]*\s+)*(?P<target>[^\s;&|]+)")


def rm_outside_project(cmd: str, root: Path) -> str | None:
    for m in RM_RE.finditer(cmd):
        flags = m.group(0)
        if not re.search(r"\s-[a-zA-Z]*[rR]", flags):
            continue
        target = m.group("target").strip("'\"")
        if target in ("/", "~", "*", ".", "..") or target.startswith(("~", "$HOME")):
            return target
        if target.startswith("/"):
            try:
                Path(target).resolve().relative_to(root.resolve())
            except ValueError:
                return target
        if target.startswith(".."):
            return target
    return None


def main() -> int:
    if os.environ.get("FLOW_GUARD", "").lower() == "off":
        return 0
    data = read_input()
    root = project_dir(data)
    flow, _ = find_state(root)
    if not flow:
        return 0
    cmd = (data.get("tool_input") or {}).get("command", "")
    if not cmd:
        return 0
    for pattern, message in RULES:
        if re.search(pattern, cmd, re.I):
            print(f"[{flow} guard] {message}", file=sys.stderr)
            return 2
    message = ai_attribution(cmd)
    if message:
        print(f"[{flow} guard] {message}", file=sys.stderr)
        return 2
    target = rm_outside_project(cmd, root)
    if target:
        print(f"[{flow} guard] rm -r вне папки проекта ({target}). Это шлюз: спросите человека.",
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
