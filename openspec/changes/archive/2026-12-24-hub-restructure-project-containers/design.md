# Design

## Context

См. `proposal.md`. Хаб остаётся публичным (`yet-another-pet-projects`); отдельный приватный репозиторий не создаётся. Хаб уже владеет OpenSpec-корнем для своих правил, поэтому проектное планирование должно быть явно отделено от корневого `openspec/`.

## Goals / Non-Goals

**Goals:**

- Сделать `projects/<slug>/` контейнером: `spec/`, `agent.md`, вложенный code-репозиторий `<slug>/`.
- Сохранить рабочими `scripts/projects.py` и OpenSpec-команды для проекта.
- Не менять код/README code-репозитория сверх удаления planning-обвязки и добавления pointer-конфига.

**Non-Goals:**

- Не делать хаб приватным и не менять удалённые репозитории.
- Не переносить историю OpenSpec в отдельный git-репозиторий: спецификации остаются в хабе.
- Не менять структуру `libs/` внутри code-репозитория.

## Decisions

### Раскладка

`ROOT/projects/<slug>/<slug>/` — code-репозиторий (полное имя проекта вместо примера `code`). `ROOT/projects/<slug>/spec/` — OpenSpec store: `spec/openspec/**` содержит specs/changes/config, `spec/.openspec-store/store.yaml` содержит `id: <slug>` и remote хаба. `ROOT/projects/<slug>/agent.md` — проектные инструкции для агента, перенесённые из `AGENTS.md` code-репозитория и адаптированные под новое расположение.

Store регистрируется локально через `openspec store setup <slug> --path ... --no-init-git --remote <hub-url>`: store лежит внутри публичного git-репозитория хаба, а не является отдельным репозиторием. При новой машине после clone хаба достаточно повторить `store register <spec-path>` (или setup с `--no-init-git`).

Code-репозиторий сохраняет минимальный `openspec/config.yaml` с `store: <slug>`. Это единственный оставшийся planning-файл в нём: без него поиск OpenSpec-корня поднялся бы к `openspec/` хаба и команды попали бы не туда. Сам `spec/` в code-репозитории удаляется.

### Git и скрипты

В `.gitignore` хаба паттерн `/projects/*` с отрицанием оставляет `projects/README.md`; чтобы отслеживать контейнеры, нужно разрешить `projects/*/` и затем игнорировать всё внутри, кроме `spec/**` и `agent.md`. Вложенный code-репозиторий остаётся игнорируемым. `scripts/projects.py` получает функцию контейнера `project_dir(slug)` и code-путь `project_dir(slug) / slug`; `cmd_sync` создаёт родителя перед clone. Остальные команды используют тот же path helper.

`agent.md` и `spec/` входят в хаб; `openspec/` хаба не меняется. В документации ссылки на `projects/<slug>/...` обновляются на `projects/<slug>/<slug>/...`, а на `<slug>/agent.md` и `<slug>/spec/` — явно. Старый ADR можно пометить лишь если он противоречит текущим правилам; основной источник — README/AGENTS/WORKFLOW/ENVIRONMENT.

## Risks / Trade-offs

- Вложенный Git-репозиторий внутри хаба: паттерны `.gitignore` должны гарантировать, что его файлы не попадут в индекс хаба → проверить `git check-ignore` и `git status`.
- Store-корень не является отдельным Git-репозиторием: `openspec` допускает `--no-init-git`; при регистрации на другой машине нужно повторить локальную регистрацию → описать это в `agent.md`/docs.
- Два OpenSpec-корня рядом (хаб и store проекта): из code-репозитория root выбирается через pointer `store:`; из контейнера/хаба нужно явно `--store <slug>` → проверить `openspec list --json` из обоих мест.
- Открытый DSH в code-репозитории не увидит `agent.md` из родителя как `AGENTS.md` → основной режим работы из корня хаба; в документации зафиксировать.
