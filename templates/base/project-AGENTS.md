# AGENTS.md

Это `AGENTS.md` пет-проекта `<НАЗВАНИЕ>` — инструкции для агента в контейнере проекта. Он лежит в `projects/<slug>/AGENTS.md` в хабе yet-another-pet-projects, а не в code-репозитории. Если DSH открыт в code-репозитории, файл из родительского контейнера не подхватится — читай его явно; основной режим — из корня хаба.

## Что это

Один независимый пет-проект из хаба yet-another-pet-projects. Его code-репозиторий — `projects/<slug>/<slug>/`; OpenSpec store проекта — `projects/<slug>/spec/` с id `<slug>`; проектные скиллы — `projects/<slug>/.agents/skills/`.

Перед работой прочитай `README.md` code-репозитория (особенно раздел `## Checks`), релевантные спеки в `projects/<slug>/spec/openspec/specs/` и активные changes в `projects/<slug>/spec/openspec/changes/`.

## Правила

- Отвечай пользователю на языке его сообщения (обычно по-русски).
- Артефакты и документация — на русском; код, идентификаторы и commit messages — на английском.
- Имена — kebab-case. Change-id — `<verb>-<object>` (например, `add-rate-limit`); capability — локальное имя (`core`, `parser`).
- Не трогай секреты и не делай `git commit` / `git push` без явной просьбы пользователя.
- Не добавляй зависимости без необходимости; если добавил — объясни, зачем.
- Держи изменение в рамках проекта: код — в code-репозитории `projects/<slug>/<slug>/`, спеки и change — в store `projects/<slug>/spec/`.

## OpenSpec

- Основной режим — из корня хаба. Из него команды проекта требуют `--store <slug>`. Из code-репозитория `projects/<slug>/<slug>/` работает обычный вызов: его `openspec/config.yaml` содержит `store: <slug>`. Перед записью проверь `openspec list --json`: `root.path` = `projects/<slug>/spec`, `root.store_id` = `<slug>`.
- Мелкие правки без изменения поведения — напрямую, change не заводи.
- Нетривиальные изменения поведения — через OpenSpec store проекта:
  1. `/openspec-explore` — если идея или требования неясны.
  2. `/openspec-propose <change-id>` — proposal, delta-спеки, design, tasks. Код на этом шаге не меняется.
  3. Покажи пользователю план и дождись согласия; правки плана — `/openspec-update-change <change-id>`.
  4. `/openspec-apply-change <change-id>` — иди по `tasks.md`, отмечай чекбоксы; отклоняться от спеки без обновления change нельзя.
  5. Проверки → `/openspec-verify-change <change-id>` → `/openspec-archive-change <change-id>`.
- `openspec validate --all` должен проходить: из code-репозитория или `openspec validate --all --store <slug>` из корня хаба; после архивации — тоже.
- Постоянная спека — `projects/<slug>/spec/openspec/specs/<capability>/spec.md`; `design.md` живёт только в change.
- `openspec-*` в `.agents/skills/` сгенерированы: не правь их вручную.

## Перед ответом «готово»

1. Пройдены проверки из `## Checks` README (или честно сказано, что их нет).
2. `openspec validate --all` проходит, если менялись спеки или change.
3. `git diff` просмотрен; лишние файлы не затронуты.
4. В ответе: что изменено, чем проверено, что осталось открытым.
