# AGENTS.md

Это корневой контракт для агентов. DSH загружает его автоматически; `AGENTS.md` внутри проекта уточняет его.

## Контекст

`yet-another-pet-projects` — корневой репозиторий для нескольких независимых пет-проектов и библиотек, а не одно приложение. Код проекта живёт в `projects/<slug>/`. В корне лежат общие правила, OpenSpec-контур, скиллы и инфраструктура.

Перед работой прочитай:

1. этот файл;
2. `projects/<slug>/README.md` и `projects/<slug>/AGENTS.md`, если они есть;
3. релевантные спеки в `openspec/specs/` и активный change в `openspec/changes/`.

## Базовые правила

- Отвечай пользователю на языке его сообщения (обычно по-русски).
- Тексты и артефакты OpenSpec — на русском (`openspec/config.yaml`); код, идентификаторы и сообщения коммитов — на английском.
- Имена slug, change-id и capability — kebab-case. Change-id начинается со slug проекта: `<slug>-<verb>-<object>`.
- Один проект — одна папка `projects/<slug>/`; не создавай файлы проекта в корне.
- Держи изменение в границах одного проекта. Если нужно затронуть корень или другой проект — сначала объясни зачем и получи согласие.
- Не трогай секреты (`.env*`, ключи, credentials) и чужие проекты. Не делай `git commit` и `git push` без явной просьбы пользователя.
- Не добавляй зависимости без необходимости; если добавил — объясни, зачем.
- Прямые указания пользователя важнее этого файла; более близкий `AGENTS.md` проекта важнее корневых правил.

## OpenSpec: когда и как

- Мелкая правка без изменения поведения (опечатка, форматирование, локальный однострочный фикс) — делай напрямую, change не заводи.
- Нетривиальное изменение поведения — только через OpenSpec:
  1. `/openspec-explore` — если идея или требования ещё неясны.
  2. `/openspec-propose <change-id>` — создаёт change в `openspec/changes/<change-id>/`: `proposal.md`, delta-спеки, `design.md` (если нужен) и `tasks.md`. Код на этом шаге не меняется.
  3. Покажи пользователю план и дождись согласия. Правки плана — `/openspec-update-change <change-id>`.
  4. `/openspec-apply-change <change-id>` — выполняй `tasks.md` по порядку и отмечай чекбоксы. Не отклоняйся от спеки: если план оказался неверным, обнови change и согласуй его.
  5. Проверь результат (см. ниже) → `/openspec-verify-change <change-id>` → `/openspec-archive-change <change-id>`.
- Постоянная спека — `openspec/specs/<capability>/spec.md`. Capability проекта: `<slug>` или `<slug>-<capability>`.
- Не переноси implementation detail в постоянную спеку — для этого есть `design.md` внутри change.
- `openspec/changes/archive/` — история, а не источник истины. Источник истины — `openspec/specs/`.
- Если менялся change или спеки — до ответа пользователю выполни `openspec validate --all`.

## Перед ответом «готово»

1. Выполнены проверки из раздела `## Checks` в README проекта (либо явно сказано, что их нет).
2. `openspec validate --all` проходит, если менялись спеки или change.
3. Изменения не выходят за рамки задачи; `git diff` просмотрен.
4. Спеки и документация отражают новое поведение; выполненные tasks отмечены.
5. В ответе: что изменено, чем проверено, что осталось открытым.

## DSH

- Скиллы лежат в `.agents/skills/`. OpenSpec-скиллы сгенерированы: не редактируй `openspec-*` вручную, обновляй через `openspec update`.
- Роутер — `/openspec`; отдельные скиллы — `/openspec-propose`, `/openspec-apply-change`, `/openspec-verify-change`, `/openspec-archive-change` и т. д.
- Полезные команды: `openspec list`, `openspec list --specs`, `openspec status --change <id>`, `openspec validate --all`.
- Для независимого исследования или ревью можно использовать субагентов; итоговые правки и проверка остаются на основном агенте.
- Многошаговую работу веди через timeline-инструменты DSH, если они доступны.
- `AGENTS.local.md` — личные переопределения, он в `.gitignore`; не коммить его.

## Карта репозитория

| Путь | Назначение |
|---|---|
| `projects/<slug>/` | код, тесты и README проекта |
| `projects/README.md` | реестр проектов |
| `openspec/specs/` | постоянные capability-спеки |
| `openspec/changes/` | активные change-планы |
| `openspec/changes/archive/` | архив завершённых change |
| `docs/WORKFLOW.md` | подробный процесс |
| `docs/ENVIRONMENT.md` | окружение, установка и обновление |
| `docs/adr/` | принятые решения об окружении и общих правилах |
| `docs/templates/` | шаблоны README проекта и decision-заметки |
| `.agents/skills/` | DSH-скиллы (OpenSpec и локальные) |

Новый проект: `/new-pet-project <slug> <идея>` (или вручную по [docs/WORKFLOW.md](docs/WORKFLOW.md)).
