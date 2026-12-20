# yet-another-pet-projects

Корневой хаб для пет-проектов и небольших библиотек. Сами проекты — отдельные Git-репозитории; здесь живут реестр, общие правила и агентное окружение.

Сейчас это стартовый каркас: проектов ещё нет.

## Структура

| Путь | Назначение |
|---|---|
| [`projects.json`](projects.json) | Манифест: slug, полный repo URL, статус и описание каждого проекта. |
| [`projects/README.md`](projects/README.md) | Генерируемый реестр проектов. |
| `projects/<slug>/` | Локальный клон отдельного репозитория (в git не попадает). |
| [`scripts/projects.py`](scripts/projects.py) | add / list / render / check / sync / status для проектов. |
| [`openspec/`](openspec/) | OpenSpec самого хаба. У каждого пет-проекта — свой `openspec/` в его репозитории. |
| [`docs/`](docs/) | Общие соглашения, шаблоны и заметки об окружении. |
| [`.agents/skills/`](.agents/skills/) | Скиллы DeepSeek Harness для хаба. |
| [`AGENTS.md`](AGENTS.md) | Контракт для агентов; DSH загружает его автоматически. |

## Проекты

Пет-проекты — отдельные репозитории (GitHub, GitLab, self-hosted — любой хостинг). Их полные clone URL лежат в `projects.json`; локальные клоны — в `projects/<slug>/` — игнорируются гитом.

```powershell
python scripts/projects.py add my-lib https://github.com/Wintari/my-lib.git --description "..." --status idea
python scripts/projects.py sync          # клонировать отсутствующие / fast-forward существующие
python scripts/projects.py status
python scripts/projects.py check         # манифест + актуальность реестра
```

После правки `projects.json`: `python scripts/projects.py render` — таблица в `projects/README.md` генерируется автоматически. Подробнее — [docs/WORKFLOW.md](docs/WORKFLOW.md).

## C++ проекты

Стартовый набор C++ лежит в [docs/templates/cpp/README.md](docs/templates/cpp/README.md): `.clang-format` (дефолт из preview-репозитория), `.clang-tidy`, профиль `cppcheck` с Python-раннером. Скопируй файлы в корень нового C++ проекта. Общие практики и договорённости — [docs/CPP_PRACTICES.md](docs/CPP_PRACTICES.md).

## Как работать

**Управление — из корня хаба.** `/openspec` — OpenSpec хаба; `/new-pet-project <slug> <full-repo-url> [описание]` — добавить проект в манифест, склонировать и подготовить его OpenSpec.

Работа над проектом `<slug>` тоже идёт из корня: попроси агента «в проекте `<slug>` ...». Он прочитает `projects/<slug>/AGENTS.md` и README, а команды OpenSpec и git выполнит с рабочей директорией `projects/<slug>/` (workdir shell-инструмента). Перед записью агент проверяет, что `openspec list --json` оттуда показывает `root.path` проекта, а не корневой `openspec/`.

Можно открыть DSH и в `projects/<slug>/` — тогда его `AGENTS.md`, `.agents/skills/` и `openspec/` подхватятся автоматически; это необязательно.

Полный OpenSpec-цикл (explore → propose → review → apply → verify → archive) — в [docs/WORKFLOW.md](docs/WORKFLOW.md).

## Проверка

```powershell
openspec validate --all
python scripts/projects.py check
```

Эти проверки запускаются в GitHub Actions на каждый push и pull request (`.github/workflows/openspec-validate.yml`).

## Окружение

- DSH читает [AGENTS.md](AGENTS.md) и скиллы из `.agents/skills/`.
- OpenSpec CLI 2.4.1 установлен глобально; скиллы хаба подключены в project scope (`skillsScope: project`).
- В машинный профиль OpenSpec добавлен workflow `verify`; остальные опциональные workflow выключены.
- Установка, обновление и детали — [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md).
