# <Название игры>

Игра на Godot 4 (GDScript), ведётся оркестратором gameflow. Состояние: `docs/gameflow/STATE.md`.

## Команды

- Тесты: `scripts/run_tests.sh`
- Запуск игры: `godot --path . ` (или кнопка в редакторе)
- Формат: `gdformat .` и `gdlint .`, если установлен gdtoolkit

## Документы

- GDD: `docs/gameflow/gdd.md`
- Архитектура: `docs/gameflow/architecture.md`, `docs/gameflow/adr/`
- Стиль: `docs/gameflow/style-guide.md`
- Плейтесты: `docs/gameflow/playtests/`

## Правила

- Статическая типизация в GDScript.
- Логика в `logic/` без узлов и с тестами, числа баланса в `data/*.tres`.
- Расширение объёма относительно GDD только после согласия.
- В `main` не пушить, только PR.
- В коммитах, ветках, тегах и PR никаких упоминаний ИИ или Claude: без трейлеров Co-Authored-By, строк «Generated with» и ссылок на сессии.
- Этот файл, `.claude/` и `docs/gameflow/` не коммитятся (`flow-core:local-files`). В коде, README и коммитах на них не ссылаться.
