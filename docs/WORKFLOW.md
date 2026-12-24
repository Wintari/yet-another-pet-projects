# Рабочий процесс

Хаб не монолитен. Каждый пет-проект — отдельный Git-репозиторий с кодом. Его OpenSpec store, инструкции агента и скиллы живут рядом с code-репозиторием, в контейнере проекта внутри хаба. У хаба — свой OpenSpec-корень.

## Контейнер проекта

| Где | Что находится |
|---|---|
| Хаб (`yet-another-pet-projects`) | `projects.json`, `scripts/`, `docs/`, шаблоны, корневой `openspec/`, `AGENTS.md`, `.agents/skills/` |
| Контейнер (`projects/<slug>/`) | `AGENTS.md`, `spec/` (OpenSpec store с id `<slug>`), `.agents/skills/` |
| Code-репозиторий (`projects/<slug>/<slug>/`) | код, README с `## Checks`, `openspec/config.yaml` с `store: <slug>` |

`projects/<slug>/spec/` — OpenSpec store: `spec/openspec/{config.yaml,specs,changes}` и `spec/.openspec-store/store.yaml` (id `<slug>`, remote хаба). Store лежит в git хаба; вложенный code-репозиторий — отдельный клон, который хаб игнорирует. В code-репозитории нет `openspec/specs`, `openspec/changes`, `.agents/skills` и `AGENTS.md`: их роль выполняют store, контейнерный `.agents/skills` и `AGENTS.md`.

**Основной режим — DSH открыт в корне хаба.** Отсюда ведётся управление всеми проектами: реестр, `sync`, новый проект и работа над конкретным проектом. Для проекта `<slug>` явно прочитай `projects/<slug>/AGENTS.md`; README — у code-репозитория (`projects/<slug>/<slug>/README.md`). Команды git и правки кода — с cwd `projects/<slug>/<slug>/`. Команды OpenSpec — из cwd code-репозитория (минимальный `openspec/config.yaml` указывает на store) или из корня хаба с `--store <slug>`. Перед записью проверь `openspec list --json` из code-репозитория: `root.path` должен указывать на `projects/<slug>/spec`, `root.store_id` — на `<slug>`, а не на корневой `openspec/`.

Проектный `AGENTS.md` лежит в контейнере, а не в code-репозитории. DSH, открытый в code-репозитории, видит корнем его `.git` и не подхватывает правила хаба/контейнера; если открываешь его там, читай `projects/<slug>/AGENTS.md` явно. Основной режим — корень хаба.

## Рутина и решения

По умолчанию агент сам ведёт OpenSpec-рутину (артефакты, tasks, проверки, verify, archive), а пользователь принимает только решения — цель и границы, архитектурные trade-off, зависимости, принятие плана, финальную приёмку. Формат вопросов и границы автономности — в [AGENT-ROUTINE.md](AGENT-ROUTINE.md).

## Что где лежит

| Артефакт | Хаб | Проект `<slug>` |
|---|---|---|
| Постоянная спека | `openspec/specs/<capability>/spec.md` | `projects/<slug>/spec/openspec/specs/<capability>/spec.md` |
| Change | `openspec/changes/<change-id>/` | `projects/<slug>/spec/openspec/changes/<change-id>/` |
| Архив | `openspec/changes/archive/` | `projects/<slug>/spec/openspec/changes/archive/` |
| Конфиг OpenSpec | `openspec/config.yaml` | `projects/<slug>/spec/openspec/config.yaml`; в code-репозитории — `projects/<slug>/<slug>/openspec/config.yaml` с `store: <slug>` |
| Store | — | `projects/<slug>/spec/.openspec-store/store.yaml` (`id: <slug>`) |
| Правила агента | `AGENTS.md` | `projects/<slug>/AGENTS.md` |
| Скиллы | `.agents/skills/` | `projects/<slug>/.agents/skills/` |

В change лежат `proposal.md`, delta-спеки, `design.md` (не всегда) и `tasks.md`. Архив — история завершённых change, не источник истины.

## Имена

- `slug` — kebab-case; совпадает со slug в `projects.json`, id OpenSpec store и именем code-папки `projects/<slug>/<slug>/`.
- В пет-проекте: `change-id` — `<verb>-<object>` (`add-rate-limit`), capability — локальное имя (`parser`, `core`).
- В хабе: `change-id` — `hub-<verb>-<object>`, capability — `hub-<capability>`.
- Внутри `openspec/changes/` и `openspec/specs/` (хаба или `projects/<slug>/spec/openspec/`) — один сегмент имени, без вложенных папок-неймспейсов.

## Когда change не нужен

- Вопрос, чтение, исследование без изменения кода.
- Опечатка, форматирование, локальный однострочный фикс без изменения поведения.

В остальных случаях — OpenSpec. Если сомневаешься, начни с `/openspec-explore`: он не меняет код.

## Шаги (для хаба — из корня; для проекта — из cwd `projects/<slug>/<slug>/` или с `--store <slug>` из корня хаба)

В примерах команды для хаба. Для проекта добавь `--store <slug>` (если команда его принимает) либо выполни ту же команду из code-репозитория после проверки `openspec list --json`.

### 1. Посмотреть состояние

```powershell
openspec list
openspec list --specs
openspec status --change <change-id>
```

### 2. Explore (если идея ещё сырая)

`/openspec-explore <тема>` — агент исследует код и варианты, задаёт вопросы, ничего не меняет. Когда направление стало ясным, переходи к propose.

### 3. Propose

`/openspec-propose <change-id>` создаёт в `openspec/changes/<change-id>/` (у проекта — в `projects/<slug>/spec/openspec/changes/<change-id>/`):

- `proposal.md` — зачем это и что меняется;
- `specs/.../spec.md` — delta-требования (ADDED / MODIFIED / REMOVED);
- `design.md` — технические решения, если они нужны;
- `tasks.md` — чек-лист реализации.

Код на этом шаге не меняется.

### 4. Ревью плана

Перед apply прочитай и поправь (вручную или через `/openspec-update-change <change-id>`):

- `proposal.md`: та ли это задача, понятны ли границы и что вне scope;
- `specs/`: требования проверяемые, у каждого есть сценарий WHEN/THEN, нет implementation detail;
- `design.md`: зафиксированы решения, которые ограничивают реализацию;
- `tasks.md`: задачи покрывают спеки, у каждой проверяемый результат.

### 5. Apply

`/openspec-apply-change <change-id>` — агент идёт по `tasks.md`, отмечает выполненные чекбоксы и не расширяет scope. Если выяснилось, что план неверен, сначала обнови change (`/openspec-update-change`), затем продолжай apply. Для реализации лучше начинать свежую сессию.

### 6. Verify и проверки

`/openspec-verify-change <change-id>` — проверка реализации против артефактов change (включена в профиль). Это суждение агента, а не доказательство: оно не заменяет тесты и CI. Сначала должны пройти проверки из раздела `## Checks` README code-репозитория, затем `openspec validate --all` (для проекта — `openspec validate --all --store <slug>` из корня хаба или из cwd code-репозитория).

### 7. Archive

`/openspec-archive-change <change-id>` — дельты вливаются в `openspec/specs/` (у проекта — в `projects/<slug>/spec/openspec/specs/`), change переезжает в `openspec/changes/archive/`. После архивации ещё раз выполни `openspec validate --all`.

## Проекты: манифест и клоны

Единственный машинный список — `projects.json` в корне хаба. У записи: `slug`, `repo` (полный clone URL), `description`, `status`. `repo` — полная ссылка, которую принимает `git clone`: `https://...`, `ssh://...`, `git@host:path`, `file://...`; скрипт не разбирает хост и не достраивает URL.

```powershell
python scripts/projects.py add <slug> <full-repo-url> --description "..." --status idea
python scripts/projects.py render      # обновить таблицу в projects/README.md
python scripts/projects.py check       # манифест + актуальность таблицы
python scripts/projects.py sync        # клонировать отсутствующие; существующие — pull --ff-only
python scripts/projects.py sync <slug> # только один проект
python scripts/projects.py status      # ветка и изменения по клонам
python scripts/projects.py list
```

`projects/README.md` — генерируемая витрина: таблицу между маркерами не правь вручную — правь манифест и запускай `render`; текст вокруг маркеров можно править. Code-репозитории клонируются в `projects/<slug>/<slug>/` и в git хаба не попадают. В контейнере хаб отслеживает `AGENTS.md` и `spec/**`; вложенный code-репозиторий игнорируется.

`sync` никогда не делает force/reset: грязные клоны и клоны без upstream пропускаются; для существующих используется только `git pull --ff-only`.

## Новый проект

Пет-проект — отдельный репозиторий на любом хостинге. Полный clone URL нужен заранее.

Через скилл (из корня хаба):

```text
/new-pet-project <slug> <full-repo-url> [краткое описание]
```

Скилл добавит запись в `projects.json`, перегенерирует реестр, склонирует code-репозиторий в `projects/<slug>/<slug>/` и подготовит контейнер: OpenSpec store `projects/<slug>/spec/` с id `<slug>`, `AGENTS.md` по `templates/base/project-AGENTS.md`, конфиг store по `templates/base/project-openspec-config.yaml`. В code-репозитории останется `openspec/config.yaml` с `store: <slug>` и README по `templates/base/project-README.md`. Коммит и push — только с твоего согласия.

Вручную:

```powershell
python scripts/projects.py add <slug> <full-repo-url> --description "..." --status idea
python scripts/projects.py sync <slug>
openspec store setup <slug> --path projects/<slug>/spec --no-init-git --remote <clone-url-хаба>
# затем:
# projects/<slug>/AGENTS.md из templates/base/project-AGENTS.md
# projects/<slug>/spec/openspec/config.yaml из templates/base/project-openspec-config.yaml
# projects/<slug>/<slug>/openspec/config.yaml: store: <slug>
# projects/<slug>/<slug>/README.md из templates/base/project-README.md, если README ещё нет
```

Шаблоны: `templates/base/project-AGENTS.md`, `templates/base/project-README.md`, `templates/base/project-openspec-config.yaml`.

## Шаблоны стеков

Шаблоны и живые практики для конкретных языков/стеков — [templates/README.md](../templates/README.md). Для проекта нужного стека следуй `templates/<stack>/README.md` (что копировать и какие проверки добавить в `## Checks`); практики — `templates/<stack>/PRACTICES.md`. Корневые документы стековых деталей не содержат.

## Полезно знать

- Корневые `/openspec-*` относятся к `openspec/` хаба. Для проекта — `--store <slug>` или cwd code-репозитория.
- У каждого проекта свой OpenSpec store `projects/<slug>/spec/` с id `<slug>`; `openspec init` в корне уже выполнен и для проектов его повторять не надо.
- Проектный `AGENTS.md` лежит в контейнере и не попадает в code-репозиторий; в корневой сессии читай его явно. Основной режим — корень хаба.
- После clone хаба на новой машине store нужно зарегистрировать локально: `openspec store register projects/<slug>/spec --id <slug> --yes`; затем `openspec validate --all --store <slug>`.
- `design.md` живёт в change; в постоянную спеку попадает только поведение.
- Не читай архив без необходимости и не используй его как описание текущего поведения.
- Обновление CLI и скиллов — в [ENVIRONMENT.md](ENVIRONMENT.md).
