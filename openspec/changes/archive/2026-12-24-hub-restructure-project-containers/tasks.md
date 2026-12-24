# Tasks

## 1. Контейнер проекта

- [x] 1.1 Перенести code-репозиторий в `projects/yet-another-cpp-utils/yet-another-cpp-utils/` и создать рядом `spec/` и `agent.md`. Проверка: `project container` содержит ровно эти три элемента; `git -C` code-пути видит прежнюю ветку и staged-изменения.
- [x] 1.2 Перенести `openspec/` code-репозитория в `spec/openspec/`; оставить минимальный `openspec/config.yaml` с `store: yet-another-cpp-utils`; удалить `.agents` и `AGENTS.md` из code-репозитория. Проверка: `openspec list --json` из code-пути указывает root на `spec`, а не на хаб.
- [x] 1.3 Зарегистрировать `spec/` как локальный store `yet-another-cpp-utils` через setup/register с `--no-init-git` и remote хаба; добавить `spec/.openspec-store/store.yaml`. Проверка: `openspec validate --all --store yet-another-cpp-utils` проходит.

## 2. Хаб, скрипты и документация

- [x] 2.1 Обновить `.gitignore` хаба: отслеживать `projects/*/spec/**` и `projects/*/agent.md`, игнорировать вложенный code-репозиторий. Проверка: `git check-ignore` для code-пути true, для spec/agent false; `git status --short` не показывает code-файлы.
- [x] 2.2 Обновить `scripts/projects.py` под `projects/<slug>/<slug>` и создание контейнера перед clone. Проверка: `python scripts/projects.py check`, `status` и `sync --dry-run` проходят; `status` показывает перенесённый code-репозиторий.
- [x] 2.3 Обновить `AGENTS.md`, README, `projects/README.md`, docs/WORKFLOW/ENVIRONMENT и шаблоны под контейнер/store. Проверка: grep не находит старых путей как канонических; `python scripts/projects.py check` и `openspec validate --all` зелёные.
- [x] 2.4 Переписать `agent.md` из старого AGENTS.md с путями нового контейнера и store. Проверка: файл существует, упоминает полный путь code-репозитория и store id.

## 3. Интеграция

- [x] 3.1 Проверить OpenSpec из code-репозитория и из store, `ctest`/coderoot Checks не затронуты; просмотреть `git diff` хаба и code-репозитория.
