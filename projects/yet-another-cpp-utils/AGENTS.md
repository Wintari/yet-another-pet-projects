# AGENTS.md

Это инструкции пет-проекта `yet-another-cpp-utils` в контейнере `projects/yet-another-cpp-utils/` хаба `yet-another-pet-projects`. Если DSH открыт в code-репозитории, файл из родительского контейнера не подхватится — открывай DSH лучше из корня хаба и читай `projects/yet-another-cpp-utils/AGENTS.md` явно. Прямые указания пользователя важнее.

## Где что лежит

Пути ниже — от корня хаба `yet-another-pet-projects` (на этой машине `D:\Desktop\yet-another-pet-projects`).

- `projects/yet-another-cpp-utils/yet-another-cpp-utils/` — code-репозиторий: код, тесты и `README.md` с разделом `## Checks`. Это отдельный Git-репозиторий.
- `projects/yet-another-cpp-utils/spec/` — OpenSpec store с id `yet-another-cpp-utils`: `spec/openspec/{config.yaml,specs,changes}` и `spec/.openspec-store/store.yaml`.
- `projects/yet-another-cpp-utils/AGENTS.md` — этот файл.
- `projects/yet-another-cpp-utils/.agents/skills/` — проектные скиллы.
- `projects/yet-another-cpp-utils/yet-another-cpp-utils/openspec/config.yaml` — минимальный указатель в code-репозитории: `store: yet-another-cpp-utils`.

## Что это

Один независимый пет-проект из хаба yet-another-pet-projects. Код и тесты живут в code-репозитории, спеки и change — в OpenSpec store контейнера.

Стек: C++20, CMake ≥3.26. CMake-модуль — `cmake/cppUtils.cmake`; декларации под-библиотек — в корневом `CMakeLists.txt`; библиотеки — `libs/expected`, `libs/reflect` и `libs/staticHash` (namespace `yautils`).

Перед работой прочитай `README.md` code-репозитория (особенно раздел `## Checks`), релевантные спеки в `projects/yet-another-cpp-utils/spec/openspec/specs/` и активные changes в `projects/yet-another-cpp-utils/spec/openspec/changes/`.

## Организация работы

- Основной режим — DSH открыт в корне хаба. Открывать DSH в code-репозитории не нужно: там `AGENTS.md` не загрузится автоматически. Если DSH открыт не в корне хаба, прочитай этот файл явно.
- Код, тесты и README меняй в code-репозитории `projects/yet-another-cpp-utils/yet-another-cpp-utils/`; git-команды для него выполняй с cwd `projects/yet-another-cpp-utils/yet-another-cpp-utils/`.
- OpenSpec-команды выполняй из code-репозитория (его `openspec/config.yaml` указывает на store) или из корня хаба с `--store yet-another-cpp-utils`.
- Перед записью проверь `openspec list --json` из code-репозитория: `root.path` должен указывать на `projects/yet-another-cpp-utils/spec`, `root.store_id` = `yet-another-cpp-utils`, а не на корневой `openspec/`.

## Правила

- Отвечай пользователю на языке его сообщения (обычно по-русски).
- Артефакты и документация — на русском; код, идентификаторы и commit messages — на английском.
- Имена — kebab-case. Change-id — `<verb>-<object>` (например, `add-rate-limit`); capability — локальное имя (`core`, `parser`).
- Не трогай секреты и не делай `git commit` / `git push` без явной просьбы пользователя.
- Все изменения в `main` — только через отдельную ветку и pull request (MR) с ревью пользователя. Не коммить напрямую в `main` и не мержить PR без явного согласия.
- Не добавляй зависимости без необходимости; если добавил — объясни, зачем.
- Исключения и RTTI запрещены: API и реализация — `noexcept`, без `throw`; библиотеки собираются с `-fno-exceptions -fno-rtti`.
- Имена: camelCase для функций, переменных, файлов и папок; CamelCase для типов; snake_case запрещён. Исключения для имён файлов/папок — только конвенционные (`CMakeLists.txt`, `README.md`, `.github/`, OpenSpec change-id, внешние skill-имена и устанавливаемые CMake package-файлы вроде `cpp_utils-config.cmake` / `cpp_utils-targets.cmake`) и служебные имена контейнера (`AGENTS.md`, `spec/`, `.agents/`). Шаблонные параметры — значащие (`ValueT`, `ErrorT`, не `T`/`E`). Логические операторы — `and`, `or`, `not`; `&&` только для rvalue-ссылок.
- Держи изменение в рамках проекта: код — в code-репозитории, спеки — в store контейнера; всё нужное для проекта должно быть в них.

## OpenSpec

- **Порядок работы: spec → test → code.** Сначала зафиксируй требуемое поведение в спеке, затем добавь/обнови тест, и только потом код. Не начинать с реализации без спеки и теста.
- Мелкие правки без изменения поведения — напрямую, change не заводи.
- Нетривиальные изменения поведения — через OpenSpec store `yet-another-cpp-utils` (id store совпадает со slug; локального `openspec/` в code-репозитории нет):
  1. `/openspec-explore` — если идея или требования неясны.
  2. `/openspec-propose <change-id>` — proposal, delta-спеки, design, tasks. Код на этом шаге не меняется.
  3. Покажи пользователю план и дождись согласия; правки плана — `/openspec-update-change <change-id>`.
  4. `/openspec-apply-change <change-id>` — иди по `tasks.md`, отмечай чекбоксы; отклоняться от спеки без обновления change нельзя.
  5. Проверки → `/openspec-verify-change <change-id>` → `/openspec-archive-change <change-id>`.
- Из code-репозитория: `openspec list --json`, `openspec validate --all`. Из корня хаба: `openspec list --store yet-another-cpp-utils --json`, `openspec validate --all --store yet-another-cpp-utils`.
- `openspec validate --all` (или с `--store yet-another-cpp-utils` из корня хаба) должен проходить; после архивации — тоже.
- Постоянная спека — `projects/yet-another-cpp-utils/spec/openspec/specs/<capability>/spec.md`; `design.md` живёт только в change.
- Сгенерированные `openspec-*` скиллы в `projects/yet-another-cpp-utils/.agents/skills/` не правь вручную.

## Перед ответом «готово»

1. Пройдены проверки из `## Checks` README code-репозитория (или честно сказано, что их нет).
2. `openspec validate --all` проходит, если менялись спеки или change (из code-репозитория или с `--store yet-another-cpp-utils` из корня хаба).
3. `git diff` просмотрен в code-репозитории и в хабе (`AGENTS.md`, `spec/`); лишние файлы не затронуты.
4. В ответе: что изменено, чем проверено, что осталось открытым.
