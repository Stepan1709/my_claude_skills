---
name: ci-setup
description: Настраивает экономный CI на GitHub Actions и Dependabot для Python-проекта на uv - одна быстрая job на PR, интеграционные тесты с PostgreSQL только на main или по метке, кэш, таймауты, отмена старых прогонов, Dependabot с группами и лимитами. Использовать в фазе 5 devflow и когда нужно завести или удешевить CI в Python-репозитории.
---

# CI для Python-проекта

Правила в `flow-core:frugal-ci`. Здесь готовые шаблоны.

## Шаги

1. Посмотри, что уже есть в `.github/`. Если workflow есть, сначала аудит агентом `flow-core:ci-auditor`, потом правки, а не замена с нуля.
2. Скопируй [templates/ci.yml](templates/ci.yml) в `.github/workflows/ci.yml` и подгони:
   - путь для mypy (`src`), маркеры pytest, команду миграций;
   - сервис БД: убери job `integration`, если интеграционных тестов нет;
   - версии actions: проверь актуальные мажорные версии `actions/checkout` и `astral-sh/setup-uv` по их документации, Dependabot будет обновлять их дальше.
3. Скопируй [templates/dependabot.yml](templates/dependabot.yml) в `.github/dependabot.yml`. Убери экосистемы, которых в проекте нет.
4. Создай метку `run-integration` в репозитории, если используется GitHub Issues (`gh label create run-integration`), иначе скажи человеку создать её.
5. Проверь YAML локально, если есть `actionlint`. Не ставь его сам.
6. Коммит `ci: ...` в ветке, PR. Первый прогон смотрит человек.

## Деплой

Отдельный workflow `deploy.yml` только по тегу `v*` или вручную (`workflow_dispatch`), с `environment: production`, чтобы GitHub просил подтверждение. Цель деплоя и секреты выбирает человек. Пока цель не выбрана, деплой не настраивается, это открытый вопрос в STATE.md.

## Что сказать человеку

- Сколько примерно минут в месяц уйдёт при его темпе (PR в неделю, пуши в main), с допущениями.
- Как запустить интеграционные тесты на PR: поставить метку `run-integration`.
