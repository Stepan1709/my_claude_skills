---
name: python-init
description: Инициализация нового Python-бэкенд проекта по стандартам devflow - uv, src-структура, ruff, pytest, mypy, pre-commit, docs/, CLAUDE.md, .gitignore, .env.example. Использовать в фазе 0 devflow и когда нужно с нуля завести Python-проект с хорошими настройками.
argument-hint: "[имя пакета]"
---

# Инициализация Python-проекта

Работаешь в папке проекта человека. Проверь, что `uv` и `git` установлены (`uv --version`, `git --version`). Если `uv` нет, не ставь его сам: скажи человеку, как установить, и остановись.

## Шаги

1. `git init`, если репозитория нет, и исключение локальных файлов по шагу 1 `flow-core:local-files`, если его ещё нет.
2. `uv init --package <имя>`: структура `src/<имя>/`. Версию Python возьми из ТЗ или актуальную стабильную, которую поддерживают выбранные библиотеки.
3. Зависимости из ADR по стеку. По умолчанию для веб-сервиса: `uv add fastapi uvicorn pydantic-settings sqlalchemy alembic psycopg` (драйвер под выбранный способ доступа к БД). Каждая зависимость вне ТЗ и ADR: шлюз.
4. Инструменты разработки: `uv add --dev pytest pytest-cov ruff mypy pre-commit`.
5. Настройки инструментов добавь в `pyproject.toml` из [templates/pyproject-tools.toml](templates/pyproject-tools.toml).
6. `.pre-commit-config.yaml` из [шаблона](templates/pre-commit-config.yaml), затем `uv run pre-commit autoupdate` (подставит актуальные версии) и `uv run pre-commit install`.
7. `.gitignore` для Python (`.venv/`, `__pycache__/`, `.env`, `.mypy_cache/`, `.ruff_cache/`, `.pytest_cache/`, `dist/`, `htmlcov/`).
8. `.env.example` с переменными, которые будут нужны, и `src/<имя>/settings.py` на pydantic-settings, если это веб-сервис.
9. Папки: `tests/` с одним проходящим тестом, `docs/devflow/` (с подпапкой `adr/`).
10. `CLAUDE.md` из [шаблона](templates/CLAUDE.template.md), коротко. Файл локальный.
11. `.claude/settings.json` проекта с отключённой подписью Claude Code в коммитах и PR (правило `flow-core:git-conventions`). Если файл уже есть, добавь только ключ `attribution`:
   ```json
   { "attribution": { "commit": "", "pr": "", "sessionUrl": false } }
   ```
12. Проверка: `uv run ruff format --check . && uv run ruff check . && uv run mypy src && uv run pytest`.
13. Первый коммит `chore: init project` по правилам `flow-core:git-conventions`. Перед ним `git status --short`: в списке нет `CLAUDE.md`, `.claude/` и `docs/devflow/`.

## Правила

- Не создавай удалённый репозиторий и не пушь без явной просьбы человека.
- Docker и CI на этом шаге не нужны: они появятся в фазах 2 и 5.
