---
name: game-ci
description: Экономный CI для игры на Godot 4 на GitHub Actions - тесты gdUnit4 в контейнере godot-ci на PR и в main, экспорт и загрузка на itch.io через butler только по тегу, Dependabot только для actions раз в месяц. Использовать в фазах 0 и 10 gameflow и когда нужно завести или удешевить CI игрового репозитория.
---

# CI для игры

Правила в `flow-core:frugal-ci`. Здесь шаблоны.

## Тесты (фаза 0)

1. Скопируй [templates/tests.yml](templates/tests.yml) в `.github/workflows/tests.yml`.
2. Замени `4.X` на версию Godot из `project.godot` (`config/features`). Проверь, что такой тег образа `barichello/godot-ci` существует, и что в образе есть шаблоны экспорта этой версии.
3. Проверь, что `scripts/run_tests.sh` есть и работает локально.
4. Скопируй [templates/dependabot.yml](templates/dependabot.yml) в `.github/dependabot.yml`.

Экспорт на каждый PR не делаем: это самая дорогая часть.

## Релиз (фаза 10)

1. Скопируй [templates/release.yml](templates/release.yml) в `.github/workflows/release.yml`.
2. Пресеты экспорта человек создаёт в редакторе (Project → Export), имена должны совпасть с `matrix.preset`. Платформы, которых нет в GDD, убери из матрицы.
3. Сверь шаги с README godot-ci: путь к шаблонам экспорта и наличие `butler` в образе менялись между версиями.
4. Скажи человеку, что ему нужно сделать самому: создать страницу игры на itch.io (можно черновиком), получить API-ключ butler, положить его в секрет репозитория `BUTLER_API_KEY`, а в переменные репозитория `ITCH_USER` и `ITCH_GAME`. Ключ ты не видишь и не просишь.
5. Запуск по тегу `v*` после шлюза публикации.

## Расход минут

Тесты в контейнере обычно укладываются в пару минут с кэшем импорта. Экспорт трёх платформ дороже, но только по тегу. Скажи человеку оценку при его темпе.
