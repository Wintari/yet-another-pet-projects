---
name: new-pet-project
description: Register a new pet project that lives in its own git repository — add its full clone URL to projects.json, render the registry, clone it into the container projects/<slug>/<slug>, and bootstrap the project's OpenSpec store, AGENTS.md and README. Use when the user wants to start or add a pet project to this hub.
---

# Новый пет-проект

Пет-проект — отдельный Git-репозиторий. Скилл регистрирует его в хабе и готовит контейнер проекта. Запускается из корня хаба.

## Вход

`<slug> <full-repo-url> [краткое описание]`

- `slug` — kebab-case (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), ещё не занят в `projects.json`.
- `repo` — полный clone URL: `https://...`, `ssh://...`, `git@host:path`, `file://...`. Если дали короткое `owner/repo` — попроси полный URL; не достраивай хост сам.
- Если аргументов не хватает — спроси, не выдумывай.

## Раскладка

- `projects/<slug>/` — контейнер проекта: `AGENTS.md`, `spec/` (OpenSpec store с id `<slug>`), `.agents/skills/`.
- `projects/<slug>/<slug>/` — code-репозиторий (отдельный git; локальный клон).
- `projects/<slug>/spec/` — OpenSpec store: `spec/openspec/{config.yaml,specs,changes}` и `spec/.openspec-store/store.yaml`; он входит в хаб, а не в code-репозиторий.
- В code-репозитории остаётся только `openspec/config.yaml` с `store: <slug>`. Не клади туда `openspec/specs`, `openspec/changes`, `.agents/skills` или `AGENTS.md`.

## Шаги

1. Проверь входные данные и прочитай `projects.json`.
2. Добавь запись и перегенерируй реестр:
   `python scripts/projects.py add <slug> <repo-url> --description "<описание>" --status idea`
3. Склонируй: `python scripts/projects.py sync <slug>` — code-репозиторий появится в `projects/<slug>/<slug>/`. Если clone не удался — остановись и покажи ошибку.
4. В контейнере `projects/<slug>/` (только если файла ещё нет — существующее не затирай):
   - `AGENTS.md` отсутствует → скопируй `templates/base/project-AGENTS.md` в `projects/<slug>/AGENTS.md`, замени `<НАЗВАНИЕ>`, `<slug>` и остальные плейсхолдеры.
   - `spec/` отсутствует → создай и зарегистрируй OpenSpec store: `openspec store setup <slug> --path projects/<slug>/spec --no-init-git --remote <clone-url-хаба>`. `remote` — clone URL хаба, не проекта. Если store уже есть в хабе после clone — зарегистрируй его: `openspec store register projects/<slug>/spec --id <slug> --yes`.
   - `projects/<slug>/spec/openspec/config.yaml` приведи к `templates/base/project-openspec-config.yaml`, заменив `<НАЗВАНИЕ>`, `<slug>` и описание проекта.
   - `projects/<slug>/<slug>/README.md` отсутствует → создай по `templates/base/project-README.md`, замени `<НАЗВАНИЕ>`, `<slug>` и остальные плейсхолдеры.
   - `projects/<slug>/<slug>/openspec/config.yaml` → минимальный указатель: `store: <slug>`. Каталог `openspec/` в code-репозитории нужен только для этого файла.
   - проектные OpenSpec-скиллы — `projects/<slug>/.agents/skills/`. Если CLI создал их внутри code-репозитория, перенеси каталог в контейнер; не редактируй `openspec-*` вручную и не оставляй их копию в code-репозитории.
   - если пользователь назвал стек и для него есть `templates/<stack>/` — прочитай `templates/README.md` и `templates/<stack>/README.md`, примени шаблон по инструкции (обычно — скопировать файлы в code-репозиторий, не затирая существующие; шаблонный README не копируй). Стек-практики — `templates/<stack>/PRACTICES.md`.
5. Проверь: `openspec list --json` из `projects/<slug>/<slug>/` → `root.path` = `projects/<slug>/spec`, `root.store_id` = `<slug>`; `openspec validate --all --store <slug>` из корня хаба. Покажи `git -C projects/<slug>/<slug> status --short`. Не делай commit/push в проект без явной просьбы пользователя.
6. Следующий шаг — работа из корня: попроси агента вести проект `<slug>` (он явно прочитает `projects/<slug>/AGENTS.md` и выполнит команды с cwd `projects/<slug>/<slug>/` или с `--store <slug>`), затем `/openspec-propose <change-id>` (например, `bootstrap`). Открывать DSH в code-репозитории не обязательно: его `AGENTS.md` там не загрузится.

## Границы

- Меняй только `projects.json`, сгенерированный `projects/README.md` и файлы контейнера `projects/<slug>/` (и обычные файлы code-репозитория, если применяешь шаблон стека).
- Не создавай change в корневом `openspec/`: у проекта свой OpenSpec store `projects/<slug>/spec/` с id `<slug>`.
- Не переписывай `repo` на другой хост и не добавляй submodules.
