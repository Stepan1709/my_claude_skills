#!/bin/sh
# Запуск Python-скрипта хука на Linux, macOS и Windows (Git Bash).
# Ищет рабочий Python 3.9+: $FLOW_PYTHON, python3, python, py -3.
# Использование: sh run_py.sh [--guard|--notice] <script.py>
#   --guard   защитный хук: без Python блокирует команду (exit 2), если в проекте идёт devflow/gameflow
#   --notice  хук начала сессии: без Python показывает, как это исправить (exit 1, не блокирует)
#   без флага без Python молча пропускает (exit 0)

mode=quiet
case "$1" in
  --guard) mode=guard; shift ;;
  --notice) mode=notice; shift ;;
esac
script="$1"

export PYTHONUTF8=1 PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1

probe() {
  "$@" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' </dev/null >/dev/null 2>&1
}

if [ "$mode" = guard ] && [ "$(printf '%s' "$FLOW_GUARD" | tr 'A-Z' 'a-z')" = off ]; then
  exit 0
fi

if [ -n "$FLOW_PYTHON" ] && probe "$FLOW_PYTHON"; then
  exec "$FLOW_PYTHON" "$script"
fi
for cand in python3 python; do
  if command -v "$cand" >/dev/null 2>&1 && probe "$cand"; then
    exec "$cand" "$script"
  fi
done
if command -v py >/dev/null 2>&1 && probe py -3; then
  exec py -3 "$script"
fi

# Python не найден
root=$(printf '%s' "${CLAUDE_PROJECT_DIR:-$PWD}" | tr '\\' '/')
active=no
for flow in devflow gameflow; do
  [ -f "$root/docs/$flow/STATE.md" ] && active=yes
done
[ "$active" = yes ] || exit 0

msg="flow-core: не найден Python 3.9+ (пробовал FLOW_PYTHON, python3, python, py -3), хуки devflow/gameflow не работают. Установите Python и откройте новый терминал или укажите путь к python.exe в переменной FLOW_PYTHON в env настроек Claude Code."
case "$mode" in
  guard)
    echo "$msg Защитный хук не может проверить команду, поэтому блокирует её. Временно отключить защиту: FLOW_GUARD=off." >&2
    exit 2 ;;
  notice)
    echo "$msg" >&2
    exit 1 ;;
esac
exit 0
