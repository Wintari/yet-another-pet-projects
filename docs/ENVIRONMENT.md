# Агентное окружение

Проверено 2026-12-20 на этой машине:

- DeepSeek Harness 0.3.0-rc.4 (desktop);
- Node.js 22.20.0 — для OpenSpec CLI;
- Python 3.11.4 — для scripts/projects.py (только stdlib; в Linux/CI — python3);
- OpenSpec CLI 2.4.1, установлен глобально через npm;
- профиль OpenSpec: `custom` (core-набор + `verify`);
- LLVM 22.1.8: clang-format, clang-tidy, clangd (`C:\Program Files\LLVM\bin`);
- cppcheck 2.23.0 (`C:\Program Files\Cppcheck`).

## Что настроено

- **Хаб**: OpenSpec-корень в корне (`openspec/`), `AGENTS.md`, скиллы в `.agents/skills/` (8 OpenSpec-скиллов + локальный `new-pet-project`).
- **Реестр проектов**: `projects.json` (slug, полный repo URL, статус, описание) + генерируемый `projects/README.md`; `scripts/projects.py` — add/list/render/check/sync/status.
- **Пет-проекты — отдельные репозитории.** Их клоны лежат в `projects/<slug>/` и игнорируются гитом (`/projects/*`, но не `projects/README.md`; `projects.json` — в корне и отслеживается).
- **У каждого пет-проекта — свой OpenSpec-корень**: `projects/<slug>/openspec/`, свой `AGENTS.md`, свои `.agents/skills/` (их создаёт `openspec init --tools dsh --scope project --language ru`). Шаблоны — `docs/templates/project-*.md` и `project-openspec-config.yaml`.
- **C++**: шаблон в `docs/templates/cpp/` (`.clang-format` из preview-репо, `.clang-tidy`, профиль cppcheck + Python-раннер), общие практики — `docs/CPP_PRACTICES.md`. LLVM 22.1.8 и cppcheck 2.23.0 установлены; их каталоги добавлены в user PATH (текущий процесс DSH увидит новый PATH после перезапуска; до этого — абсолютные пути).
- CI: `.github/workflows/openspec-validate.yml` запускает `openspec validate --all` и `python3 scripts/projects.py check` на push и pull request.

## Два контекста DSH

**Основной режим — DSH открыт в корне хаба.** `projectRoot` = корень хаба: загружаются корневые `AGENTS.md` и `.agents/skills` (OpenSpec хаба + `new-pet-project`), а `/openspec-*` работают с корневым `openspec/`. Отсюда ведётся управление реестром, `sync` и новыми проектами, а также работа над проектом `<slug>`: прочитай `projects/<slug>/AGENTS.md`, а команды OpenSpec/git запускай с cwd `projects/<slug>/` (workdir shell-инструмента). Проверка перед записью: `openspec list --json` из этой директории должен вернуть `root.path` = `.../projects/<slug>`, а не корневой `openspec/`.

**Альтернатива — DSH открыт в `projects/<slug>/`.** Ближайший `.git` — репозиторий проекта, поэтому загружаются его `AGENTS.md`, его `.agents/skills` и его `openspec/`. Правила и спеки хаба в этот контекст не попадают — это самостоятельный проект.
- DSH читает `AGENTS.md` от корня Git до текущего каталога; `AGENTS.local.md` и `CLAUDE.local.md` — личные оверлеи, они в `.gitignore`.
- Скиллы DSH читает из `<projectRoot>/.agents/skills`; `.dsh/skills` (если появится) приоритетнее и может перекрыть одноимённый скилл. Здесь `.dsh/skills` не используется.
- CLI должен быть в PATH: OpenSpec-скиллы вызывают команду `openspec`.

## Проверить

Из корня хаба:

```powershell
openspec --version
openspec config list
openspec validate --all
python scripts/projects.py check
python scripts/projects.py list
```

Для пет-проекта (cwd = `projects/<slug>/`; открывать DSH там необязательно):

```powershell
openspec validate --all
```

В чате DSH в корне набери `/openspec` или `/new-pet-project ...`. Если каталог скиллов не обновился, открой новый чат.

## Обновить

```powershell
npm install -g @fission-ai/openspec@latest
openspec update   # в корне хаба
openspec update   # в каждом проекте, где есть свои скиллы
openspec --version
```

`openspec update` обновляет скиллы до версии установленного CLI в том репозитории, где запущен. Сгенерированные `openspec-*` скиллы не редактируй вручную — правки в `openspec/config.yaml` и `docs/` переживут обновление.

Профиль OpenSpec — машинная настройка (не коммитится). Сейчас включены `propose`, `explore`, `apply`, `update`, `sync`, `archive`, `verify` из `%APPDATA%\openspec\config.json`. Добавить или убрать workflow:

```powershell
openspec config profile   # интерактивный выбор
openspec update           # применить в текущем репозитории
```

## Ограничения и заметки

- Манифест `projects.json` — только в корне хаба. У каждого проекта свой OpenSpec; общие правила для новых проектов лежат в шаблонах, а не в общем OpenSpec-корне.
- `repo` в манифесте — полный clone URL (`https://...`, `ssh://...`, `git@host:path`, `file://...`). Скрипт ничего не достраивает и не предполагает GitHub.
- `sync` не делает force/reset: грязные клоны и клоны без upstream пропускаются; для существующих используется только `git pull --ff-only`.
- `openspec validate` проверяет структуру, а не соответствие коду. Соответствие подтверждают тесты, ревью и проверки из `## Checks`.
- OpenSpec CLI по умолчанию собирает анонимную статистику. Отключить: `openspec config set telemetry.enabled false`.
