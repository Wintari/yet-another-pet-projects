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
- **У каждого проекта свой OpenSpec store**: `projects/<slug>/spec/` с id `<slug>` — `spec/openspec/{config.yaml,specs,changes}` и `spec/.openspec-store/store.yaml`. В code-репозитории каталога `openspec/` нет; `openspec list --store <slug> --json` из контейнера, корня хаба или cwd code-репозитория возвращает `root.path` = `projects/<slug>/spec` и `root.store_id` = `<slug>`. Без `--store` внутри хаба OpenSpec найдёт корневой `openspec/` хаба, а не store. `AGENTS.md` в контейнере — бывший `AGENTS.md` code-репозитория. Шаблоны — `templates/base/` (`project-AGENTS.md`, `project-README.md`, `project-openspec-config.yaml`, `adr.md`); стековые шаблоны и практики — `templates/<stack>/` (индекс: `templates/README.md`).
- CI: `.github/workflows/openspec-validate.yml` запускает `openspec validate --all`, регистрирует и валидирует каждый проект store из `projects/*/spec`, а также `python3 scripts/projects.py check` на push и pull request.

## Контекст DSH

**Работа над проектом — DSH открыт в контейнере `projects/<slug>/`.** Там лежат `AGENTS.md` и `spec/`; DSH читает `AGENTS.md` контейнера. Code-репозиторий `projects/<slug>/<slug>/` содержит только код, тесты и README; git и правки кода — с его cwd. OpenSpec-команды проекта выполняй с `--store <slug>` из контейнера, корня хаба или cwd code-репозитория: без `--store` внутри хаба OpenSpec найдёт корневой `openspec/` хаба, а не store. Проверка перед записью: `openspec list --store <slug> --json` возвращает `root.path` = `.../projects/<slug>/spec`, `root.store_id` = `<slug>`. Управление хабом, реестром, `sync` и новыми проектами — из корня хаба (`projectRoot` = корень хаба, загружаются корневые `AGENTS.md` и `.agents/skills`); если сессия открыта в корне, прочитай `projects/<slug>/AGENTS.md` явно.

Проектный `AGENTS.md` лежит в контейнере, а не в code-репозитории, и каталога `openspec/` в code-репозитории нет. DSH, открытый в code-репозитории, берёт его `.git` как projectRoot: правила хаба и `AGENTS.md` из контейнера в такой контекст не попадают; для проекта открывай DSH в контейнере.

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

Для пет-проекта (cwd — контейнер `projects/<slug>/`; `--store` обязателен):

```powershell
openspec list --store <slug> --json   # root.path = .../projects/<slug>/spec, root.store_id = <slug>
openspec validate --all --store <slug>
```

В чате DSH в контейнере проекта набери `/openspec`; для нового проекта из корня — `/new-pet-project ...`. Если каталог скиллов не обновился, открой новый чат.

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
