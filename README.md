# my_claude_skills

Личный маркетплейс плагинов Claude Code для агентской разработки полного цикла: от размытой идеи до работающего и поддерживаемого продукта.

| Плагин | Для чего | Главные команды |
|--------|----------|-----------------|
| `devflow` | Python-бэкенд: ТЗ, архитектура, план, TDD, экономный CI/CD, документация, UAT, ревью, релиз, развитие | `/devflow:start "идея"`, `/devflow:start`, `/devflow:adopt`, `/devflow:status` |
| `gameflow` | 2D инди-игры на Godot 4: GDD, прототип, архитектура сцен, тесты, ассеты, плейтесты, баланс, релиз на itch.io | `/gameflow:start "идея"`, `/gameflow:start`, `/gameflow:adopt`, `/gameflow:status` |
| `flow-core` | Общее ядро: шлюзы, файл состояния, правила вопросов, принципы кода, правила коммитов и PR, экономный CI и Dependabot, документация, ревью, разведка готовых проектов, развитие | ставится вместе с devflow или gameflow |

## Установка

Команды выполняются на вашей машине, в терминале:

```bash
# 1. Маркетплейс из этого репозитория
claude plugin marketplace add Stepan1709/my_claude_skills

# 2. Оркестраторы (flow-core поставится сам как зависимость)
claude plugin install devflow@flow-skills
claude plugin install gameflow@flow-skills

# 3. Скиллы Мэтта Покока (рекомендуется, оркестраторы используют их, если они есть)
claude plugin install mattpocock-skills@claude-plugins-official
```

В уже открытой сессии после установки выполните `/reload-plugins`. Чтобы включить плагин только для одного репозитория, добавьте `--scope project`.

Один раз в каждом репозитории, где используете скиллы Покока, запустите `/mattpocock-skills:setup-matt-pocock-skills`: он спросит про трекер задач, метки и папку документации.

Обновление:

```bash
claude plugin marketplace update flow-skills
claude plugin update flow-core@flow-skills
claude plugin update devflow@flow-skills
claude plugin update gameflow@flow-skills
```

Новая версия загрузится в следующей сессии или после `/reload-plugins` в открытой.

## Как пользоваться

**Новый проект.** Создайте пустую папку, откройте в ней Claude Code и напишите `/devflow:start "сервис для ..."` или `/gameflow:start "tower defense про ..."`. Оркестратор заведёт `docs/devflow/STATE.md` (или `docs/gameflow/STATE.md`) и пойдёт по фазам, останавливаясь на шлюзах.

**Продолжить.** `/devflow:start` без аргументов: он прочитает STATE.md и продолжит с места остановки. При старте сессии хук сам напомнит Claude, что проект ведётся devflow.

**Готовый проект.** `/devflow:adopt` или `/gameflow:adopt`: разведка четырьмя агентами только на чтение, восстановление архитектуры и контекста, базовая линия, вопросы вам, Шлюз 0, дальше обычные фазы.

### Фазы devflow

0 Инициализация → 1 Идея и ТЗ (Шлюз 1) → 2 Архитектура (Шлюз 2) → 3 План → 4 Реализация → 5 CI/CD → 6 Документация → 7 Тестирование и UAT (Шлюз 3) → 8 Ревью → 9 Релиз (Шлюз 4) → 10 Развитие.

### Фазы gameflow

0 Инициализация → 1 GDD (шлюз) → 2 Прототип (шлюз) → 3 Архитектура → 4 План → 5 Реализация → 6 Ассеты (шлюз стиля) → 7 Тесты и плейтест (шлюз на каждый) → 8 Баланс → 9 Ревью → 10 Релиз (шлюз публикации) → 11 Развитие.

### Шлюзы

Агент останавливается и ждёт вашего явного «да» на: утверждение ТЗ/GDD и архитектуры, приёмку UAT и плейтестов, деплой в прод и публикацию, мерж в `main`, всё необратимое, новые зависимости вне ТЗ и ADR, любые траты.

## Коммиты и PR без упоминаний ИИ

В коммитах, ветках, тегах, PR, релизах и CHANGELOG не должно быть следов ИИ: никаких трейлеров `Co-Authored-By`, строк «Generated with Claude Code» и ссылок на сессии. Это обеспечено тремя способами:

1. Скилл `flow-core:git-conventions` с правилами коммитов и PR, на него ссылаются оба оркестратора.
2. `devflow:python-init`, `gameflow:godot-init` и режим adopt кладут в проект `.claude/settings.json` с отключённой подписью Claude Code:
   ```json
   { "attribution": { "commit": "", "pr": "", "sessionUrl": false } }
   ```
3. Защитный хук блокирует `git commit`, `git tag`, `gh pr create` и `gh release create` с такими строками, имена веток со словами claude, ai, agent, bot и смену `user.name` и `user.email`.

Чтобы подпись не появлялась и в проектах без оркестратора, добавьте тот же ключ `attribution` в свой `~/.claude/settings.json`.

## Файлы агентской работы не попадают в репозиторий

`CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, `.claude/`, `.mcp.json`, `docs/devflow/` и `docs/gameflow/` живут только на вашей машине. В `docs/devflow/` и `docs/gameflow/` лежит всё, что пишут оркестраторы: STATE.md, ТЗ или GDD, архитектура, ADR, глоссарий, тикеты, отчёты.

В репозиторий идут обычные документы для людей: `README.md`, `CHANGELOG.md`, `.env.example` и, если вы включите это в `public_docs` в STATE.md, `docs/adr/` и `docs/architecture.md`, переписанные как обычная инженерная документация. Документы, которые были в репозитории раньше, остаются на месте.

Как это обеспечено (подробно в скилле `flow-core:local-files`):

1. Оркестратор при старте и в режиме adopt вписывает эти пути в `.git/info/exclude`. Это тот же `.gitignore`, только локальный: он не коммитится, поэтому сам не выдаёт работу агентов.
2. Защитный хук не даёт добавить их в индекс и закоммитить, в том числе через `git add -A` и `git commit -a`.
3. В режиме adopt оркестратор показывает, что из этого git уже отслеживает и есть ли следы ИИ в истории коммитов, и предлагает `git rm --cached`. Историю он не переписывает: это требует force-push и ломает клоны и открытые PR, решаете вы.

### Резервная копия и другой компьютер

Раз эти файлы не в репозитории, сохраняйте их сами. Два варианта:

- копировать `CLAUDE.md`, `.claude/` и `docs/devflow/` (или `docs/gameflow/`) в папку вне проекта или в облачную папку;
- держать их в отдельном приватном репозитории поверх той же рабочей папки:
  ```bash
  git init --bare "$HOME/.local-notes/<проект>.git"
  alias notes='git --git-dir="$HOME/.local-notes/<проект>.git" --work-tree=.'
  notes config status.showUntrackedFiles no
  notes add -f CLAUDE.md .claude docs/devflow
  notes commit -m "sync"
  notes remote add origin <url приватного репозитория>
  notes push -u origin HEAD
  ```
  На другом компьютере: `git clone --bare <url> "$HOME/.local-notes/<проект>.git"`, тот же `alias`, затем `notes checkout -- CLAUDE.md .claude docs/devflow` в папке проекта.

## Хуки

Хуки работают, только если в проекте есть `docs/devflow/STATE.md` или `docs/gameflow/STATE.md`, поэтому другие проекты они не трогают.

Нужен Python 3.9 или новее. Хуки сами ищут `python3`, `python` или `py -3`, так что на Windows подходит обычная установка с python.org. Если Python стоит в нестандартном месте, укажите путь в переменной `FLOW_PYTHON` в блоке `env` настроек Claude Code. На Windows хуки запускаются через Git Bash, он ставится вместе с Git for Windows.

Если Python не найден, хук начала сессии пишет, как это исправить, а защитный хук блокирует команды в проектах под оркестратором, чтобы опасные команды не прошли без проверки.

| Хук | Плагин | Что делает |
|-----|--------|------------|
| SessionStart | flow-core | напоминает Claude фазу и где лежит STATE.md, предупреждает, если файлы агентской работы не исключены из git или уже отслеживаются |
| PreToolUse (Bash, PowerShell) | flow-core | блокирует файлы агентской работы в `git add` и `git commit`, упоминания ИИ в коммитах, ветках и PR, force-push, пуш в main/master, `gh pr merge`, удаление данных в БД, `rm -r` вне проекта, удаление инфраструктуры, публикацию через butler |
| Stop | flow-core | в фазе реализации гоняет быстрые тесты и не даёт закончить с красными тестами; выключается `stop_tests: off` в STATE.md |
| PostToolUse | devflow | `ruff format` и `ruff check --fix` для изменённого `.py`, если ruff установлен |
| PostToolUse | gameflow | `gdformat` и `gdlint` для изменённого `.gd`, если установлен gdtoolkit |

Отключить защитный хук целиком: переменная окружения `FLOW_GUARD=off` в настройках Claude Code.

## Решения по умолчанию

Взяты рекомендации из документа «Полный цикл разработки в Claude Code: сравнение и план настройки». Всё меняется правкой скиллов.

1. Основа: скиллы Мэтта Покока, оркестратор над ними. Без них работает на собственных описаниях фаз.
2. Свой репозиторий как личный маркетплейс (этот).
3. Ядро плюс два плагина: `flow-core`, `devflow`, `gameflow`.
4. Трекер: GitHub Issues с меткой `devflow`, если есть `gh` и удалённый репозиторий, иначе файлы в `docs/devflow/tickets/`.
5. Стек бэкенда: uv, FastAPI, PostgreSQL, SQLAlchemy 2 + Alembic, pytest, ruff, mypy, Docker.
6. Шлюзы: Шлюз 0 для готовых проектов и четыре основных. Режим разрешений не меняется: какой вы выбрали в Claude Code, такой и работает.
7. Экономный CI: только Linux, одна быстрая job, интеграционные тесты на `main` или по метке `run-integration`, Dependabot раз в месяц с группами и лимитом PR. Цель деплоя не задана, оркестратор спросит.
8. Ревьюер, документатор, аудитор CI и аналитик плейтестов работают на модели sonnet, архитекторы на модели сессии.
9. Пилоты: `/devflow:adopt` на существующем проекте и `/devflow:start` на небольшом новом.
10. devflow и gameflow собраны сразу, на общем ядре.
11. Игры: Godot 4 и GDScript со статической типизацией, тесты gdUnit4.
12. Графика в Aseprite (Aseprite MCP по желанию), PixelLab выключен. Первый жанр советуем небольшой: tower defense или bullet heaven.

## Что ставите сами

Плагины ничего не устанавливают на вашу машину. По необходимости:

- для всех: Python 3.9+ и Git (на Windows Git for Windows с Git Bash);
- для devflow: `uv`, `git`, `gh` (для GitHub Issues и PR), Docker для интеграционных тестов;
- для gameflow: Godot 4 (в PATH или через `GODOT_BIN`), gdUnit4 в проекте, по желанию gdtoolkit, Aseprite, Godot MCP и Aseprite MCP;
- для релиза игры: аккаунт itch.io и ключ butler в секретах репозитория.

## Структура

```
.claude-plugin/marketplace.json
plugins/
  flow-core/   skills: state, gates, grilling, principles, git-conventions, local-files, frugal-ci, docs-sync, review, adopt-recon, evolve
               agents: reviewer, ci-auditor, docs-writer, scout
  devflow/     skills: start, adopt, status, python-init, ci-setup, uat, release
               agents: architect, test-writer
  gameflow/    skills: start, adopt, status, godot-init, prototype, assets, playtest, balance, game-ci, game-release
               agents: game-designer, godot-architect, playtest-analyst
```

Проверка структуры: `claude plugin validate plugins/devflow` (и для остальных).
