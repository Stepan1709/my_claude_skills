"""PreToolUse для Bash и PowerShell: блокирует опасные команды в проектах под devflow/gameflow.

Действует, только если в проекте есть docs/devflow/STATE.md или docs/gameflow/STATE.md.
Кроме опасных команд не пускает в git файлы агентской работы (LOCAL_ONLY в flow_state.py).
Отключить целиком: переменная окружения FLOW_GUARD=off в настройках Claude Code.
"""
from __future__ import annotations

import os
import re
import shlex
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from flow_state import (  # noqa: E402
    LOCAL_ONLY,
    find_state,
    git_names,
    is_local_only,
    project_dir,
    read_input,
)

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


def absolute_target(target: str) -> Path | None:
    """Абсолютный путь из аргумента rm, с учётом путей Git Bash (/d/...) и C:/ на Windows."""
    t = target.replace("\\", "/")
    if os.name == "nt":
        m = re.match(r"^/([a-zA-Z])(/.*)?$", t)
        if m:
            t = f"{m.group(1)}:{m.group(2) or '/'}"
    if t.startswith("/") or re.match(r"^[A-Za-z]:/", t):
        return Path(t)
    return None


def rm_outside_project(cmd: str, root: Path) -> str | None:
    for m in RM_RE.finditer(cmd):
        flags = m.group(0)
        if not re.search(r"\s-[a-zA-Z]*[rR]", flags):
            continue
        target = m.group("target").strip("'\"")
        if target in ("/", "~", "*", ".", "..") or target.startswith(("~", "$HOME")):
            return target
        path = absolute_target(target)
        if path is not None:
            try:
                path.resolve().relative_to(root.resolve())
            except ValueError:
                return target
        if target.startswith(".."):
            return target
    return None


# --- Файлы агентской работы не попадают в git ---

GIT_ADD_RE = re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?(?:add|stage)\b(?P<args>[^;&|]*)", re.I)
GIT_COMMIT_RE = re.compile(r"\bgit\s+(?:-C\s+\S+\s+)?commit\b(?P<args>[^;&|]*)", re.I)
# Ключи commit, за которыми идёт значение, а не путь
COMMIT_VALUE_FLAGS = {"-m", "-F", "-C", "-c", "-t", "--message", "--file", "--author", "--date",
                      "--template", "--fixup", "--squash", "--reuse-message", "--reedit-message",
                      "--trailer", "--cleanup", "-S", "--gpg-sign"}


def split_args(args: str) -> list[str]:
    try:
        return shlex.split(args, posix=True)
    except ValueError:
        return args.split()


def would_stage_all(root: Path) -> list[str]:
    """Что добавит git add -A: изменённые отслеживаемые и неисключённые новые файлы."""
    return (git_names(root, "diff", "--name-only", "--diff-filter=d")
            + git_names(root, "ls-files", "--others", "--exclude-standard"))


def parent_of_local(spec: str) -> bool:
    spec = spec.replace("\\", "/").rstrip("/")
    while spec.startswith("./"):
        spec = spec[2:]
    if spec in ("", ".", "*", ":/", ":"):
        return True
    return any(item.lower().startswith(spec.lower() + "/") for item in LOCAL_ONLY)


def local_files_block(cmd: str, root: Path) -> str | None:
    found: list[str] = []
    stage_all = False
    for m in GIT_ADD_RE.finditer(cmd):
        tokens = split_args(m.group("args"))
        force = any(t in ("-f", "--force") or re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", t) for t in tokens)
        specs = [t for t in tokens if not t.startswith("-")]
        if any(t in ("-A", "--all", "-u", "--update") for t in tokens) or not specs:
            stage_all = True
        for spec in specs:
            if is_local_only(spec):
                found.append(spec)
            elif parent_of_local(spec):
                if force:
                    found.append(spec + " (с -f)")
                stage_all = True
    commit = None
    for m in GIT_COMMIT_RE.finditer(cmd):
        commit = m
        tokens = split_args(m.group("args"))
        skip = False
        for t in tokens:
            if skip:
                skip = False
                continue
            if t in COMMIT_VALUE_FLAGS:
                skip = True
                continue
            if t.startswith("-"):
                if t == "--all" or (not t.startswith("--") and "a" in t[1:].split("m")[0]):
                    stage_all = True
                continue
            if is_local_only(t):
                found.append(t)
    if commit is not None:
        found += git_names(root, "diff", "--cached", "--name-only", "--diff-filter=d")
    if stage_all and (commit is not None or GIT_ADD_RE.search(cmd)):
        found += would_stage_all(root)
    local = sorted({f for f in found if is_local_only(f.split(" (")[0]) or f.endswith("(с -f)")})
    if not local:
        return None
    shown = ", ".join(local[:8]) + (" и другие" if len(local) > 8 else "")
    return (f"Файлы агентской работы не попадают в git: {shown}. "
            "Уберите их из индекса (git restore --staged <путь>), добавляйте файлы по именам "
            "и проверьте исключения по скиллу flow-core:local-files. "
            "Если файл уже отслеживается, предложите человеку git rm --cached.")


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
    message = local_files_block(cmd, root)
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
