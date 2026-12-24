# Proposal

## Why

Сейчас локальный клон проекта лежит прямо в `projects/<slug>/` и содержит вместе с кодом OpenSpec, `AGENTS.md` и скиллы. Нужен контейнер проекта по имени в хабе: рядом лежат `spec/`, `agent.md` и отдельный git-клонируемый code-репозиторий. Это уменьшает загрязнение code-репозитория и делает место спецификаций единым для всех проектов хаба.

## What Changes

- Каноническое расположение проекта: `projects/<slug>/<slug>/` — корень code-репозитория; рядом `projects/<slug>/spec/` и `projects/<slug>/agent.md`.
- `projects/<slug>/spec/` — OpenSpec store-корень проекта (содержит `openspec/` и `.openspec-store/store.yaml`); регистрируется локально под id `<slug>`.
- В code-репозитории остаётся только минимальный `openspec/config.yaml` с `store: <slug>`; `openspec/specs`, `openspec/changes`, `.agents/skills` и `AGENTS.md` переносятся из него.
- `scripts/projects.py` клонирует/обновляет code-репозиторий в `projects/<slug>/<slug>` и создаёт родительский контейнер.
- `.gitignore` хаба отслеживает `projects/*/spec/**` и `projects/*/agent.md`, но игнорирует вложенный code-репозиторий и `projects/README.md` остаётся генерируемым.
- Документация хаба и проектные инструкции обновляются под контейнеры и store.

## Capabilities

### New Capabilities


### Modified Capabilities


## Impact

Меняются `scripts/projects.py`, `.gitignore`, документация хаба и локальные каталоги хаба. Код и API самих библиотек не меняются; OpenSpec-контент переезжает без изменения требований.
