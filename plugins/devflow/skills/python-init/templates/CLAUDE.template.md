# <Название проекта>

Проект ведётся оркестратором devflow. Состояние и следующий шаг: `docs/devflow/STATE.md`.

## Команды

- Установить зависимости: `uv sync`
- Тесты: `uv run pytest` (интеграционные: `uv run pytest -m integration`)
- Формат и линт: `uv run ruff format . && uv run ruff check .`
- Типы: `uv run mypy src`
- Запуск: `uv run uvicorn <пакет>.main:app --reload`

## Документы

- ТЗ: `docs/devflow/spec.md`
- Архитектура: `docs/devflow/architecture.md`, решения в `docs/devflow/adr/`
- Термины: `docs/devflow/CONTEXT.md`

## Правила

- Новая зависимость только если она есть в ТЗ или ADR, иначе спросить.
- Тест на каждый критерий приёмки.
- В `main` не пушить, только PR.
- В коммитах, ветках, тегах и PR никаких упоминаний ИИ или Claude: без трейлеров Co-Authored-By, строк «Generated with» и ссылок на сессии.
- Этот файл, `.claude/` и `docs/devflow/` не коммитятся (`flow-core:local-files`). В коде, README и коммитах на них не ссылаться.
