---
name: new-pet-project
description: Register a new pet project that lives in its own git repository — add its full clone URL to projects.json, render the registry, clone it into projects/<slug>, and bootstrap the project-local OpenSpec, README and AGENTS.md. Use when the user wants to start or add a pet project to this hub.
---

# Новый пет-проект

Пет-проект — отдельный Git-репозиторий. Скилл регистрирует его в хабе и готовит проект к работе. Запускается из корня хаба.

## Вход

`<slug> <full-repo-url> [краткое описание]`

- `slug` — kebab-case (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), ещё не занят в `projects.json`.
- `repo` — полный clone URL: `https://...`, `ssh://...`, `git@host:path`, `file://...`. Если дали короткое `owner/repo` — попроси полный URL; не достраивай хост сам.
- Если аргументов не хватает — спроси, не выдумывай.

## Шаги

1. Проверь входные данные и прочитай `projects.json`.
2. Добавь запись и перегенерируй реестр:
   `python scripts/projects.py add <slug> <repo-url> --description "<описание>" --status idea`
3. Склонируй: `python scripts/projects.py sync <slug>`. Если clone не удался — остановись и покажи ошибку.
4. В `projects/<slug>/` (только если файла ещё нет — существующее не затирай):
   - `openspec/` отсутствует → выполни `openspec init --tools dsh --scope project --language ru --no-animation` (с `CI=1`).
   - `README.md` отсутствует → создай по `docs/templates/project-README.md`, замени `<НАЗВАНИЕ>`, `<slug>` и остальные плейсхолдеры.
   - `AGENTS.md` отсутствует → создай по `docs/templates/project-AGENTS.md`, замени `<НАЗВАНИЕ>`.
   - `openspec/config.yaml` только что сгенерирован → приведи к `docs/templates/project-openspec-config.yaml`, заменив `<НАЗВАНИЕ>` и `<одна строка о проекте.>` на описание проекта.
   - если это C++ проект (есть `.cpp/.hpp` или пользователь сказал): скопируй в корень проекта `docs/templates/cpp/.clang-format`, `.clang-tidy`, `cppcheck-profile.json`, `cppcheck-suppressions.txt`, `run_cppcheck.py` (шаблонный README не копируй и существующие файлы не затирай); общие практики — `docs/CPP_PRACTICES.md`.
5. Покажи `git -C projects/<slug> status --short`. Не делай commit/push в проект без явной просьбы пользователя.
6. Следующий шаг — работа из корня: попроси агента вести проект `<slug>` (он прочитает `projects/<slug>/AGENTS.md` и выполнит команды с cwd `projects/<slug>/`), затем `/openspec-propose <change-id>` (например, `bootstrap`). Открывать DSH в проекте не обязательно.

## Границы

- Меняй только `projects.json`, сгенерированный `projects/README.md` и файлы в `projects/<slug>/`.
- Не создавай change в корневом `openspec/`: у проекта свой OpenSpec-корень.
- Не переписывай `repo` на другой хост и не добавляй submodules.
