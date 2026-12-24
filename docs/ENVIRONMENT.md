# Агентное окружение

Проверено 2026-12-20 на этой машине:

- DeepSeek Harness 0.3.0-rc.4 (desktop);
- Node.js 22.20.0 — для OpenSpec CLI;
- Python 3.11.4 — для scripts/projects.py (только stdlib; в Linux/CI — python3);
- OpenSpec CLI 2.4.1, установлен глобально через npm;
- профиль OpenSpec: `custom` (core-набор + `verify`);

## Что настроено

- **Хаб**: OpenSpec-корень в корне (`openspec/`), `AGENTS.md`, скиллы в `.agents/skills/` (8 OpenSpec-скиллов + локальный `new-pet-project`).
- **Реестр проектов**: `projects.json` (slug, полный repo URL, статус, описание) + генерируемый `projects/README.md`; `scripts/projects.py` — add/list/render/check/sync/status.
- **Пет-проекты — отдельные репозитории.** Code-репозиторий проекта клонируется в `projects/<slug>/<slug>/` и игнорируется гитом хаба. В контейнере `projects/<slug>/` хаб отслеживает `AGENTS.md` и `spec/`; `.agents/skills/` перенесены туда из code-репозитория.
- **У каждого проекта свой OpenSpec store**: `projects/<slug>/spec/` с id `<slug>` — `spec/openspec/{config.yaml,specs,changes}` и `spec/.openspec-store/store.yaml`. В code-репозитории остаётся только `openspec/config.yaml` с `store: <slug>`; из его cwd `openspec list --json` возвращает `root.path` = `projects/<slug>/spec` и `root.store_id` = `<slug>`. Из корня хаба или контейнера нужен `--store <slug>`. `AGENTS.md` в контейнере — бывший `AGENTS.md` code-репозитория. Шаблоны — `templates/base/` (`project-AGENTS.md`, `project-README.md`, `project-openspec-config.yaml`, `adr.md`); стековые шаблоны и практики — `templates/<stack>/` (индекс: `templates/README.md`).
- CI: `.github/workflows/openspec-validate.yml` запускает `openspec validate --all`, регистрирует и валидирует каждый проект store из `projects/*/spec`, а также `python3 scripts/projects.py check` на push и pull request.

## Контекст DSH

**Основной режим — DSH открыт в корне хаба.** `projectRoot` = корень хаба: загружаются корневые `AGENTS.md` и `.agents/skills` (OpenSpec хаба + `new-pet-project`), а `/openspec-*` работают с корневым `openspec/`. Отсюда ведётся управление реестром, `sync` и новыми проектами, а также работа над проектом `<slug>`: явно прочитай `projects/<slug>/AGENTS.md` и README code-репозитория `projects/<slug>/<slug>/README.md`; git и код — с cwd `projects/<slug>/<slug>/`. OpenSpec-команды запускай из code-репозитория (его `openspec/config.yaml` содержит `store: <slug>`) или из корня хаба с `--store <slug>`. Проверка перед записью: `openspec list --json` из code-репозитория возвращает `root.path` = `.../projects/<slug>/spec`, `root.store_id` = `<slug>`, а не корневой `openspec/`.

Проектный `AGENTS.md` лежит в контейнере, а не в code-репозитории. DSH, открытый в code-репозитории, берёт его `.git` как projectRoot: правила хаба и `AGENTS.md` из контейнера в такой контекст не попадают; основной режим — из корня хаба.

- DSH читает `AGENTS.md` от корня Git до текущего каталога; `AGENTS.local.md` и `CLAUDE.local.md` — личные оверлеи, они в `.gitignore`.
- Скиллы DSH читает из `<projectRoot>/.agents/skills`; `.dsh/skills` (если появится) приоритетнее и может перекрыть одноимённый скилл. Здесь `.dsh/skills` не используется.
- CLI должен быть в PATH: OpenSpec-скиллы вызывают команду `openspec`.

## Store на новой машине

Store лежит внутри хаба, но его регистрация локальна. После clone хаба зарегистрируй store (пример для единственного проекта):

```powershell
openspec store register projects/yet-another-cpp-utils/spec --id yet-another-cpp-utils --yes
openspec store doctor yet-another-cpp-utils
openspec validate --all --store yet-another-cpp-utils
```

## Проверить

Из корня хаба:

```powershell
openspec --version
openspec config list
openspec validate --all
openspec validate --all --store yet-another-cpp-utils
python scripts/projects.py check
python scripts/projects.py list
```

Для пет-проекта (cwd = `projects/<slug>/<slug>/`; открывать DSH там необязательно и не рекомендуется):

```powershell
openspec list --json   # root.path = .../projects/<slug>/spec, root.store_id = <slug>
openspec validate --all
```

В чате DSH в корне набери `/openspec` или `/new-pet-project ...`. Если каталог скиллов не обновился, открой новый чат.

## Обновить

```powershell
npm install -g @fission-ai/openspec@latest
openspec update   # в корне хаба — скиллы хаба
openspec --version
```

`openspec update` обновляет скиллы в том каталоге, где запущен: из корня хаба — скиллы хаба. Сгенерированные `openspec-*` скиллы (в хабе и перенесённые в `projects/<slug>/.agents/skills/`) не редактируй вручную — правки в `openspec/config.yaml` и `docs/` переживут обновление.

Профиль OpenSpec — машинная настройка (не коммитится). Сейчас включены `propose`, `explore`, `apply`, `update`, `sync`, `archive`, `verify` из `%APPDATA%\openspec\config.json`. Добавить или убрать workflow:

```powershell
openspec config profile   # интерактивный выбор
openspec update           # применить в текущем репозитории
```

## Ограничения и заметки

- Манифест `projects.json` — только в корне хаба. У каждого проекта свой OpenSpec store `projects/<slug>/spec/` с id `<slug>`; общие правила для новых проектов лежат в шаблонах, а не в общем OpenSpec-корне.
- `repo` в манифесте — полный clone URL (`https://...`, `ssh://...`, `git@host:path`, `file://...`). Скрипт ничего не достраивает и не предполагает GitHub.
- `sync` не делает force/reset: грязные клоны и клоны без upstream пропускаются; для существующих используется только `git pull --ff-only`.
- `openspec validate` проверяет структуру, а не соответствие коду. Соответствие подтверждают тесты, ревью и проверки из `## Checks`.
- OpenSpec CLI по умолчанию собирает анонимную статистику. Отключить: `openspec config set telemetry.enabled false`.
