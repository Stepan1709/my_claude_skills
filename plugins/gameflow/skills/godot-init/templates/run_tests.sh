#!/usr/bin/env bash
# Запуск тестов gdUnit4 из терминала и из хука Stop gameflow.
# Флаги сверить с README установленной версии addons/gdUnit4.
set -euo pipefail
cd "$(dirname "$0")/.."

export GODOT_BIN="${GODOT_BIN:-$(command -v godot || true)}"
if [ -z "$GODOT_BIN" ]; then
  echo "Godot не найден: задайте GODOT_BIN или добавьте godot в PATH" >&2
  exit 0
fi

# Импорт ресурсов нужен перед первым прогоном в чистом клоне
if [ ! -d .godot ]; then
  "$GODOT_BIN" --headless --import >/dev/null 2>&1 || true
fi

set +e
./addons/gdUnit4/runtest.sh -a res://test "$@"
code=$?
set -e
# 101 у gdUnit4 значит «есть предупреждения», не падение
if [ "$code" -eq 101 ]; then exit 0; fi
exit "$code"
