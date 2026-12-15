# <Название игры>

Игра на Godot 4 (GDScript), ведётся оркестратором gameflow. Состояние: `docs/gameflow/STATE.md`.

## Команды

- Тесты: `scripts/run_tests.sh`
- Запуск игры: `godot --path . ` (или кнопка в редакторе)
- Формат: `gdformat .` и `gdlint .`, если установлен gdtoolkit

## Документы

- GDD: `docs/gdd.md`
- Архитектура: `docs/architecture.md`, `docs/adr/`
- Стиль: `docs/style-guide.md`
- Плейтесты: `docs/playtests/`

## Правила

- Статическая типизация в GDScript.
- Логика в `logic/` без узлов и с тестами, числа баланса в `data/*.tres`.
- Расширение объёма относительно GDD только после согласия.
- В `main` не пушить, только PR.
- В коммитах, ветках, тегах и PR никаких упоминаний ИИ или Claude: без трейлеров Co-Authored-By, строк «Generated with» и ссылок на сессии.
