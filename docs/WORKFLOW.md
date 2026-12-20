# Рабочий процесс

Хаб не монолитен. Каждый пет-проект — отдельный Git-репозиторий; у хаба и у каждого проекта свой OpenSpec-корень, свой `AGENTS.md` и свои DSH-скиллы.

## Два уровня

| Где | Что находится | Когда открывать DSH здесь |
|---|---|---|
| Хаб (`yet-another-pet-projects`) | `projects.json`, `scripts/`, `docs/`, шаблоны, корневой `openspec/` | Реестр, скрипты, правила, шаблоны, изменения хаба |
| Пет-проект (`projects/<slug>/`) | его код, README, `AGENTS.md`, `openspec/`, `.agents/skills/` | Любая работа над кодом проекта |

При открытии DSH внутри пет-проекта его корнем становится `.git` проекта: подхватываются `AGENTS.md` и `.agents/skills` проекта, а `openspec`-скиллы относятся к `openspec/` проекта. Правила хаба при этом не подмешиваются.

## Рутина и решения

По умолчанию агент сам ведёт OpenSpec-рутину (артефакты, tasks, проверки, verify, archive), а пользователь принимает только решения — цель и границы, архитектурные trade-off, зависимости, принятие плана, финальную приёмку. Формат вопросов и границы автономности — в [AGENT-ROUTINE.md](AGENT-ROUTINE.md).

## Что где лежит

Пути ниже — относительно того репозитория, в котором открыт DSH:

| Артефакт | Где | Смысл |
|---|---|---|
| Постоянная спека | `openspec/specs/<capability>/spec.md` | Как система должна вести себя сейчас. Обновляется при архивации change. |
| Change | `openspec/changes/<change-id>/` | `proposal.md`, delta-спеки, `design.md` (не всегда), `tasks.md`. |
| Архив | `openspec/changes/archive/` | История завершённых change. Не источник истины. |
| Правила | `AGENTS.md`, `openspec/config.yaml` | Как агент работает и что пишет в артефакты. |

## Имена

- `slug` — kebab-case; совпадает со slug в `projects.json` и с папкой локального клона `projects/<slug>/`.
- В пет-проекте: `change-id` — `<verb>-<object>` (`add-rate-limit`), capability — локальное имя (`parser`, `core`).
- В хабе: `change-id` — `hub-<verb>-<object>`, capability — `hub-<capability>`.
- Внутри `openspec/changes/` и `openspec/specs/` — один сегмент имени, без вложенных папок-неймспейсов.

## Когда change не нужен

- Вопрос, чтение, исследование без изменения кода.
- Опечатка, форматирование, локальный однострочный фикс без изменения поведения.

В остальных случаях — OpenSpec. Если сомневаешься, начни с `/openspec-explore`: он не меняет код.

## Шаги (в том репозитории, где ведётся работа)

### 1. Посмотреть состояние

```powershell
openspec list
openspec list --specs
openspec status --change <change-id>
```

### 2. Explore (если идея ещё сырая)

`/openspec-explore <тема>` — агент исследует код и варианты, задаёт вопросы, ничего не меняет. Когда направление стало ясным, переходи к propose.

### 3. Propose

`/openspec-propose <change-id>` создаёт в `openspec/changes/<change-id>/`:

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

`/openspec-verify-change <change-id>` — проверка реализации против артефактов change (включена в профиль). Это суждение агента, а не доказательство: оно не заменяет тесты и CI. Сначала должны пройти проверки из раздела `## Checks` README проекта, затем — `openspec validate --all`.

### 7. Archive

`/openspec-archive-change <change-id>` — дельты вливаются в `openspec/specs/`, change переезжает в `openspec/changes/archive/`. После архивации ещё раз выполни `openspec validate --all`.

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

`projects/README.md` — генерируемая витрина (таблица между маркерами). Не правь её вручную: правь манифест и запускай `render`. Клоны лежат в `projects/<slug>/`, они в `.gitignore` (в отличие от `projects.json` и `projects/README.md`).

`sync` никогда не делает force/reset: грязные клоны и клоны без upstream пропускаются; для существующих используется только `git pull --ff-only`.

## Новый проект

Пет-проект — отдельный репозиторий на любом хостинге. Полный clone URL нужен заранее.

Через скилл (из корня хаба):

```text
/new-pet-project <slug> <full-repo-url> [краткое описание]
```

Скилл добавит запись в `projects.json`, перегенерирует реестр, склонирует проект в `projects/<slug>/`, выполнит `openspec init --tools dsh --scope project --language ru` (если OpenSpec ещё не инициализирован), положит шаблоны README и AGENTS.md и предложит следующий шаг. Коммит и push в проект — только с твоего согласия.

Вручную:

```powershell
python scripts/projects.py add <slug> <full-repo-url> --description "..." --status idea
python scripts/projects.py sync <slug>
cd projects/<slug>
openspec init --tools dsh --scope project --language ru
# затем README.md и AGENTS.md из docs/templates/project-*.md и конфиг из project-openspec-config.yaml
```

Шаблоны: `docs/templates/project-README.md`, `docs/templates/project-AGENTS.md`, `docs/templates/project-openspec-config.yaml`.

## Полезно знать

- Работая в корне хаба, не запускай `/openspec-*` для кода пет-проекта: корневой `openspec/` относится только к хабу. Открой DSH в `projects/<slug>/`.
- У каждого проекта свой `openspec/`; `openspec init` в корне уже выполнен и для проектов его повторять не надо.
- `design.md` живёт в change; в постоянную спеку попадает только поведение.
- Не читай архив без необходимости и не используй его как описание текущего поведения.
- Обновление CLI и скиллов — в [ENVIRONMENT.md](ENVIRONMENT.md).
