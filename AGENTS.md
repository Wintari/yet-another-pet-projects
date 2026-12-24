# AGENTS.md

Это корневой контракт для агентов хаба. Он действует, когда DSH открыт в корне репозитория. В каждом пет-проекте — свой `AGENTS.md` в контейнере проекта.

## Контекст

`yet-another-pet-projects` — публичный хаб для многих независимых пет-проектов. Код каждого проекта — отдельный Git-репозиторий; его clone URL есть в `projects.json`, а локальный клон лежит в `projects/<slug>/<slug>/` и в хаб не коммитится. В контейнере `projects/<slug>/` хаб хранит `AGENTS.md`, `spec/` (OpenSpec store с id `<slug>`) и `.agents/skills/`.

Перед работой прочитай:

1. этот файл;
2. `projects.json` и `projects/README.md`, если задача про реестр;
3. `projects/<slug>/AGENTS.md` (явно) и README code-репозитория `projects/<slug>/<slug>/README.md`, если задача про проект; стек-специфичные правила — в `templates/<stack>/` (индекс: `templates/README.md`);
4. для изменений хаба — релевантные спеки в `openspec/specs/` и активные change в `openspec/changes/`; для проекта — `projects/<slug>/spec/openspec/{specs,changes}/`.

В корне `openspec/` — только OpenSpec самого хаба. Проектный OpenSpec — store `projects/<slug>/spec/` с id `<slug>`: внутри `spec/openspec/{config.yaml,specs,changes}` и `spec/.openspec-store/store.yaml`. В code-репозитории каталога `openspec/` нет. Команды OpenSpec для проекта выполняй с `--store <slug>` из контейнера, корня хаба или cwd code-репозитория: без `--store` внутри хаба OpenSpec найдёт корневой `openspec/` хаба, а не проектный store.

## Базовые правила

- Отвечай пользователю на языке его сообщения (обычно по-русски).
- Тексты и артефакты OpenSpec — на русском; код, идентификаторы и сообщения коммитов — на английском.
- Имена — kebab-case. В хабе change-id начинается с `hub-`: `hub-<verb>-<object>`; capability — `hub-<capability>`. В пет-проекте change-id — `<verb>-<object>`, capability — локальное имя.
- Не пиши код пет-проекта в корне хаба. Код проекта — только в его code-репозитории (`projects/<slug>/<slug>/` — локальный клон, не коммитится в хаб).
- Не трогай секреты (`.env*`, ключи, credentials). Не делай `git commit` и `git push` без явной просьбы пользователя.
- Не добавляй зависимости без необходимости; если добавил — объясни, зачем.
- Прямые указания пользователя важнее этого файла; инструкции проекта в его `AGENTS.md` важнее корневых правил.
- Стеко-специфичные детали (шаблоны, конфиги, практики) — только в `templates/<stack>/`, не в корневых документах.

## Рутина и решения

- Работай в режиме «агент ведёт рутину — пользователь принимает решения»: [docs/AGENT-ROUTINE.md](docs/AGENT-ROUTINE.md).
- Сам веди OpenSpec-цикл: смотри состояние, готовь и правь change-артефакты, отмечай tasks, запускай проверки, verify и archive — без просьбы пользователя вводить команды. Пользователь нужен для решений: цель, scope и acceptance criteria, архитектурные trade-off, новые зависимости, breaking changes, доступы, принятие плана до apply, финальная приёмка.
- Вопрос выноси как короткий decision brief: вопрос, варианты, рекомендация, последствия. Не переспрашивай о том, что уже решено или что написано в документах.
- После согласования change доводи его до архива сам, если не всплыло новое решение; не расширяй scope молча.
- `git commit` / `git push` — по-прежнему только по явной просьбе.
- Изменения в `main` — только через отдельную ветку и pull request (MR) с ревью пользователя. Все MR вливаются только через **squash merge** (GitHub «Squash and merge»); merge-коммиты и rebase запрещены.

## OpenSpec: когда и как (изменения хаба)

- Мелкая правка без изменения поведения — напрямую, change не заводи.
- Нетривиальное изменение поведения — через OpenSpec хаба:
  1. `/openspec-explore` — если идея или требования неясны.
  2. `/openspec-propose <change-id>` — change в `openspec/changes/<change-id>/`: proposal, delta-спеки, design, tasks. Код не меняется.
  3. Покажи план и дождись согласия; правки — `/openspec-update-change <change-id>`.
  4. `/openspec-apply-change <change-id>` — по `tasks.md`, отмечая чекбоксы.
  5. Проверки → `/openspec-verify-change <change-id>` → `/openspec-archive-change <change-id>`.
- После изменения change или спеков — `openspec validate --all`.
- `design.md` живёт в change; в постоянную спеку — только поведение.

## Пет-проекты

- **Работа над проектом идёт из контейнера `projects/<slug>/`.** Там лежат `AGENTS.md` и `spec/`; DSH, открытый в контейнере, подхватывает `AGENTS.md`. Из корня хаба ведётся управление хабом и реестром; в корневой сессии читай `projects/<slug>/AGENTS.md` явно.
- Контейнер проекта `<slug>` — `projects/<slug>/`: `AGENTS.md`, `spec/` (store id `<slug>`), `.agents/skills/`; code-репозиторий — `projects/<slug>/<slug>/` (только код, тесты и README, без `openspec/`).
- Код и тесты меняй в code-репозитории `projects/<slug>/<slug>/`; git-команды выполняй с его cwd. OpenSpec-команды проекта — с `--store <slug>` из контейнера, корня хаба или cwd code-репозитория. Перед записью проверь `openspec list --store <slug> --json`: `root.path` должен указывать на `projects/<slug>/spec`, `root.store_id` = `<slug>`. Без `--store` внутри хаба OpenSpec найдёт корневой `openspec/`, а не store.
- Корневые `/openspec-*` относятся к `openspec/` хаба. Для проекта используй `--store <slug>`; без него из контейнера, корня хаба или code-репозитория OpenSpec увидит корневой `openspec/` хаба.
- Не открывай DSH в code-репозитории: его `.git` становится корнем, и проектный `AGENTS.md` не загрузится. Если DSH открыт вне контейнера, прочитай `projects/<slug>/AGENTS.md` явно.
- Новый проект: `/new-pet-project <slug> <full-repo-url> [описание]`. Реестр — `projects.json` + `projects/README.md`; после ручной правки `projects.json` — `python scripts/projects.py render`.
- Синхронизация: `python scripts/projects.py sync [slug]` клонирует code-репозиторий в `projects/<slug>/<slug>/`; статус — `python scripts/projects.py status [slug]`. `sync` не трогает грязные клоны и делает только `--ff-only`.
- Стек проекта: открой `templates/README.md`, затем `templates/<stack>/README.md` и `PRACTICES.md`. Скопируй файлы шаблона по его README; общие шаблоны проекта — `templates/base/`.
- Реестр и скрипты — часть хаба: изменения в них идут через OpenSpec хаба.

## Перед ответом «готово»

1. Для кода проекта — выполнены проверки из `## Checks` README code-репозитория.
2. `openspec validate --all` проходит для хаба, `openspec validate --all --store <slug>` — для проекта.
3. Изменения не выходят за рамки задачи; `git diff` просмотрен.
4. Документация и спеки отражают новое поведение; выполненные tasks отмечены.
5. В ответе: что изменено, чем проверено, что осталось открытым.

## DSH

- В корне хаба: `AGENTS.md` + `.agents/skills/` (OpenSpec хаба + `new-pet-project`) — для управления хабом и реестром. Для работы над проектом открывай DSH в контейнере `projects/<slug>/`.
- Проектные `AGENTS.md`, `spec/` и `.agents/skills/` лежат в `projects/<slug>/`. В корневой сессии читай `projects/<slug>/AGENTS.md` явно: DSH в корне хаба не загружает проектные инструкции автоматически.
- DSH читает инструкции от корня Git до текущего каталога. Если открыть DSH в code-репозитории, его `.git` становится корнем и `AGENTS.md` из контейнера не загрузится. Для работы над проектом открывай DSH в контейнере `projects/<slug>/`.
- OpenSpec-скиллы сгенерированы: не редактируй `openspec-*` вручную; скиллы хаба обновляются через `openspec update` из корня.
- Многошаговую работу веди через timeline-инструменты DSH, если они доступны.
- `AGENTS.local.md` — личные переопределения, он в `.gitignore`; не коммить его.

## Карта репозитория

| Путь | Назначение |
|---|---|
| `projects.json` | манифест проектов: slug, полный repo URL, статус, описание |
| `projects/README.md` | сгенерированный реестр |
| `projects/<slug>/` | контейнер проекта: `AGENTS.md`, `spec/` (OpenSpec store), `.agents/skills/`; code-репозиторий — `projects/<slug>/<slug>/` (игнорируется гитом) |
| `scripts/projects.py` | add / list / render / check / sync / status |
| `openspec/` | OpenSpec самого хаба |
| `docs/WORKFLOW.md` | подробный процесс |
| `docs/ENVIRONMENT.md` | окружение, установка и обновление |
| `docs/adr/` | принятые решения |
| `templates/README.md` | индекс шаблонов стеков |
| `templates/base/` | общие шаблоны проекта: README code-репозитория, AGENTS.md контейнера, OpenSpec store-конфиг, ADR |
| `templates/<stack>/` | шаблон, README и PRACTICES.md конкретного стека |
| `.agents/skills/` | DSH-скиллы хаба |
