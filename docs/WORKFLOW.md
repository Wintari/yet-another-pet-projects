# Рабочий процесс

Короткая версия: **план → согласование → реализация → проверка → архив**. План и требования живут в OpenSpec, исполнение — на агенте DSH, источник истины — `openspec/specs/`.

## Что где лежит

| Артефакт | Где | Смысл |
|---|---|---|
| Постоянная спека | `openspec/specs/<capability>/spec.md` | Как система должна вести себя сейчас. Обновляется при архивации change. |
| Change | `openspec/changes/<change-id>/` | Незавершённое изменение: `proposal.md`, delta-спеки, `design.md` (не всегда), `tasks.md`. |
| Архив | `openspec/changes/archive/` | История завершённых change. Не источник истины. |
| Правила | `AGENTS.md`, `openspec/config.yaml` | Как агент работает и что пишет в артефакты. |

## Имена

- `slug` — kebab-case, совпадает с именем папки в `projects/<slug>/`.
- `change-id` — `<slug>-<verb>-<object>`, например `timer-wheel-add-hierarchy`.
- `capability` — `<slug>` или `<slug>-<capability>`, например `timer-wheel` или `timer-wheel-core`.
- Внутри `openspec/changes/` и `openspec/specs/` используй один сегмент имени: без вложенных папок-неймспейсов.

## Когда change не нужен

- Вопрос, чтение, исследование без изменения кода.
- Опечатка, форматирование, локальный однострочный фикс без изменения поведения.

В остальных случаях — OpenSpec. Если сомневаешься, начни с `/openspec-explore`: он не меняет код.

## Шаги

### 1. Посмотреть текущее состояние

```powershell
openspec list
openspec list --specs
openspec status --change <change-id>
```

### 2. Explore (если идея ещё сырая)

`/openspec-explore <тема>` — агент исследует код и варианты, задаёт вопросы, ничего не меняет. Когда направление стало ясным, переходи к propose.

### 3. Propose

`/openspec-propose <change-id>` создаёт в `openspec/changes/<change-id>/`:

- `proposal.md` — зачем это и что меняется;
- `specs/.../spec.md` — delta-требования (ADDED / MODIFIED / REMOVED);
- `design.md` — технические решения, если они нужны;
- `tasks.md` — чек-лист реализации.

Код на этом шаге не меняется.

### 4. Ревью плана

Перед apply прочитай и поправь (вручную или через `/openspec-update-change <change-id>`):

- `proposal.md`: та ли это задача, понятны ли границы и что вне scope;
- `specs/`: требования проверяемые, у каждого есть сценарий WHEN/THEN, нет implementation detail;
- `design.md`: зафиксированы решения, которые ограничивают реализацию;
- `tasks.md`: задачи покрывают спеки, у каждой проверяемый результат.

### 5. Apply

`/openspec-apply-change <change-id>` — агент идёт по `tasks.md`, отмечает выполненные чекбоксы и не расширяет scope. Если по ходу выяснилось, что план неверен, сначала обнови change (`/openspec-update-change`), затем продолжай apply. Для реализации лучше начинать свежую сессию.

### 6. Verify и проверки

`/openspec-verify-change <change-id>` — проверка реализации против артефактов change (включена в профиль). Это суждение агента, а не доказательство: оно не заменяет тесты и CI. Сначала должны пройти проверки из раздела `## Checks` README проекта, затем убедись, что `openspec validate --all` проходит.

### 7. Archive

`/openspec-archive-change <change-id>` — дельты вливаются в `openspec/specs/`, change переезжает в `openspec/changes/archive/`. После архивации ещё раз выполни `openspec validate --all`.

## Новый проект

Быстро:

```text
/new-pet-project <slug> <краткая идея>
```

Скилл создаст `projects/<slug>/README.md` по шаблону и добавит строку в `projects/README.md`. Дальше:

1. Заполнить в README цель, не-цели, стек и раздел `## Checks`.
2. Первую задачу оформить change: `/openspec-propose <slug>-bootstrap ...`.
3. Когда код появился — добавить реальные команды проверки в `## Checks`.

Вручную: скопировать `docs/templates/project-README.md` в `projects/<slug>/README.md`, заменить `<slug>` и добавить строку в `projects/README.md`.

## Полезно знать

- Не запускай `openspec init` внутри `projects/<slug>/`: у репозитория один OpenSpec-корень — в корне.
- `design.md` живёт в change; в постоянную спеку попадает только поведение.
- Не читай архив без необходимости и не используй его как описание текущего поведения.
- Обновление CLI и скиллов — в [ENVIRONMENT.md](ENVIRONMENT.md).
