---
name: godot-init
description: Инициализация проекта игры на Godot 4 по стандартам gameflow - структура папок, настройки пиксель-арта, gdUnit4 для тестов, скрипт запуска тестов, .gitignore, CLAUDE.md. Использовать в фазе 0 gameflow и когда нужно завести новый проект Godot с тестами.
argument-hint: "[название игры]"
---

# Инициализация Godot-проекта

Ничего не устанавливай на машину человека. Проверь, что есть: `godot --version` (или путь из переменной `GODOT_BIN`), `git`. Нет Godot в PATH: попроси путь к бинарнику или скажи, что тесты из терминала пока не запустятся.

## Шаги

1. `git init`, исключение локальных файлов по шагу 1 `flow-core:local-files`, `.gitignore` из [шаблона](templates/gitignore.txt), `.gitattributes` с `* text=auto eol=lf` и LFS для крупных бинарников, если человек использует LFS.
2. Если `project.godot` нет: попроси человека создать проект в редакторе Godot (так выставится правильная версия и рендерер, для 2D обычно Compatibility или Mobile) или создай минимальный `project.godot` по актуальной версии, которую он назвал.
3. Структура:
   ```
   scenes/        сцены (.tscn), по папкам: main/, levels/, actors/, ui/
   scripts/       скрипты, которые не привязаны к одной сцене
   logic/         чистая логика без узлов (тестируется без дерева сцен)
   data/          Resources (.tres) с числами баланса и контентом
   assets/        sprites/, audio/, fonts/, source/ (исходники .aseprite)
   test/          тесты gdUnit4
   docs/gameflow/ STATE.md, gdd.md, architecture.md, adr/, playtests/ (локально, не в git)
   ```
4. Пиксель-арт (если стиль такой): в настройках проекта фильтр текстур Nearest, растяжение `canvas_items` или `viewport` с целочисленным масштабированием, базовое разрешение из GDD. Изменения в `project.godot` покажи человеку.
5. gdUnit4: человек ставит его из Asset Library или копирует в `addons/gdUnit4` версию, совместимую с его Godot (сверить таблицу совместимости в README gdUnit4), и включает плагин. Ты не скачиваешь аддоны сам без его «да».
6. `scripts/run_tests.sh` из [шаблона](templates/run_tests.sh), `chmod +x`. Проверь флаги запуска по README установленной версии gdUnit4 (`addons/gdUnit4/`), они менялись между версиями.
7. Один тест-пример в `test/` на функцию из `logic/`, прогон через `scripts/run_tests.sh`.
8. gdtoolkit (`gdformat`, `gdlint`) по желанию человека: если он есть в PATH, хук форматирует `.gd` после правки.
9. `CLAUDE.md` из [шаблона](templates/CLAUDE.template.md). Файл локальный.
10. `.claude/settings.json` проекта с отключённой подписью Claude Code в коммитах и PR (правило `flow-core:git-conventions`). Если файл уже есть, добавь только ключ `attribution`:
   ```json
   { "attribution": { "commit": "", "pr": "", "sessionUrl": false } }
   ```
11. Первый коммит `chore: init godot project` по правилам `flow-core:git-conventions`. Перед ним `git status --short`: в списке нет `CLAUDE.md`, `.claude/` и `docs/gameflow/`.
