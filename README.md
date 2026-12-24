# yet-another-pet-projects

Корневой хаб для пет-проектов и небольших библиотек. Сами проекты — отдельные Git-репозитории; здесь живут реестр, общие правила, OpenSpec stores проектов и агентное окружение.

Сейчас в реестре уже есть первый проект — см. [projects/README.md](projects/README.md).

## Структура

| Путь | Назначение |
|---|---|
| [`projects.json`](projects.json) | Манифест: slug, полный repo URL, статус и описание каждого проекта. |
| [`projects/README.md`](projects/README.md) | Генерируемый реестр проектов. |
| `projects/<slug>/` | Контейнер проекта: `AGENTS.md`, `spec/` (OpenSpec store с id `<slug>`), `.agents/skills/`. Code-репозиторий — `projects/<slug>/<slug>/` (в git не попадает). |
| [`scripts/projects.py`](scripts/projects.py) | add / list / render / check / sync / status для проектов. |
| [`openspec/`](openspec/) | OpenSpec самого хаба. Проектные спеки — OpenSpec store `projects/<slug>/spec/` с id `<slug>`. |
| [`docs/`](docs/) | Общие соглашения, ADR, заметки об окружении. |
| [`templates/`](templates/README.md) | Шаблоны и практики по стекам (`templates/<stack>/`), общие — `templates/base/`. |
| [`.agents/skills/`](.agents/skills/) | Скиллы DeepSeek Harness для хаба. |
| [`AGENTS.md`](AGENTS.md) | Контракт для агентов; DSH загружает его автоматически. |

## Проекты

Пет-проекты — отдельные репозитории (GitHub, GitLab, self-hosted — любой хостинг). Их полные clone URL лежат в `projects.json`; code-репозитории клонируются в `projects/<slug>/<slug>/` и игнорируются гитом. В контейнере `projects/<slug>/` хаб хранит `AGENTS.md` и `spec/` — OpenSpec store проекта с id `<slug>`.

```powershell
python scripts/projects.py add my-lib https://github.com/Wintari/my-lib.git --description "..." --status idea
python scripts/projects.py sync          # клонировать отсутствующие / fast-forward существующие
python scripts/projects.py status
python scripts/projects.py check         # манифест + актуальность реестра
```

После правки `projects.json`: `python scripts/projects.py render` — таблица в `projects/README.md` генерируется автоматически. Подробнее — [docs/WORKFLOW.md](docs/WORKFLOW.md).

## Шаблоны стеков

Шаблоны и живые практики для конкретных языков/стеков — [templates/README.md](templates/README.md). Общие, не зависящие от стека шаблоны проекта — [templates/base/](templates/base/README.md).

Стековые детали намеренно не попадают в корневые документы: новый стек = папка `templates/<stack>/` и строка в индексе.

## Как работать

**Управление — из корня хаба.** `/openspec` — OpenSpec хаба; `/new-pet-project <slug> <full-repo-url> [описание]` — добавить проект в манифест, склонировать и подготовить его OpenSpec store.

Работа над проектом `<slug>` тоже идёт из корня: попроси агента «в проекте `<slug>` ...». Он явно прочитает `projects/<slug>/AGENTS.md` и README code-репозитория `projects/<slug>/<slug>/README.md`, а git выполнит с рабочим каталогом `projects/<slug>/<slug>/`. OpenSpec-команды можно запускать оттуда же (конфиг указывает на store) или из корня хаба с `--store <slug>`. Проверка перед записью: `openspec list --json` из code-репозитория показывает `root.path` = `projects/<slug>/spec` и `root.store_id` = `<slug>`, а не корневой `openspec/`.

Открывать DSH в code-репозитории не нужно: проектный `AGENTS.md` лежит в контейнере; DSH, открытый в code-репозитории, его не подхватит. Если DSH открыт не в корне хаба, читай его явно.

Полный OpenSpec-цикл (explore → propose → review → apply → verify → archive) — в [docs/WORKFLOW.md](docs/WORKFLOW.md).

## Проверка

```powershell
openspec validate --all
openspec validate --all --store yet-another-cpp-utils
python scripts/projects.py check
```

Эти проверки (для хаба и каждого store из `projects/*/spec`) запускаются в GitHub Actions на каждый push и pull request (`.github/workflows/openspec-validate.yml`).

## Окружение

- DSH читает [AGENTS.md](AGENTS.md) и скиллы из `.agents/skills/`.
- OpenSpec CLI 2.4.1 установлен глобально; скиллы хаба подключены в project scope (`skillsScope: project`).
- В машинный профиль OpenSpec добавлен workflow `verify`; остальные опциональные workflow выключены.
- Установка, обновление и детали — [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md).
