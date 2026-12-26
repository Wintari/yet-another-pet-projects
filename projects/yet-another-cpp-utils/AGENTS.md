# AGENTS.md

Это инструкции пет-проекта `yet-another-cpp-utils` в контейнере `projects/yet-another-cpp-utils/` хаба `yet-another-pet-projects`. Работай с AI из контейнера: здесь `AGENTS.md` и `spec/`, и DSH подхватывает этот файл. В code-репозитории `AGENTS.md` нет; если DSH открыт там, прочитай `projects/yet-another-cpp-utils/AGENTS.md` явно. Прямые указания пользователя важнее.

## Где что лежит

Пути ниже — от корня хаба `yet-another-pet-projects` (на этой машине `D:\Desktop\yet-another-pet-projects`).

- `projects/yet-another-cpp-utils/yet-another-cpp-utils/` — code-репозиторий: код, тесты и `README.md` с разделом `## Checks`. Это отдельный Git-репозиторий.
- `projects/yet-another-cpp-utils/spec/` — OpenSpec store с id `yet-another-cpp-utils`: `spec/openspec/{config.yaml,specs,changes}` и `spec/.openspec-store/store.yaml`.
- `projects/yet-another-cpp-utils/AGENTS.md` — этот файл.
- `projects/yet-another-cpp-utils/.agents/skills/` — проектные скиллы.
- В code-репозитории `projects/yet-another-cpp-utils/yet-another-cpp-utils/` нет каталога `openspec/` — только код, тесты и README.

## Что это

Один независимый пет-проект из хаба yet-another-pet-projects. Код и тесты живут в code-репозитории, спеки и change — в OpenSpec store контейнера.

Стек: C++20, CMake ≥3.26. CMake-модуль — `cmake/cppUtils.cmake`; декларации под-библиотек — в корневом `CMakeLists.txt`; библиотеки — `libs/expected`, `libs/reflect`, `libs/staticHash`, `libs/intrusiveContainers`, `libs/intrusivePtr` и `libs/allocators` (namespace `yautils` и его подпространства).

Перед работой прочитай `README.md` code-репозитория (особенно раздел `## Checks`), релевантные спеки в `projects/yet-another-cpp-utils/spec/openspec/specs/` и активные changes в `projects/yet-another-cpp-utils/spec/openspec/changes/`.

## Организация работы

- Работа с AI над проектом — из контейнера `projects/yet-another-cpp-utils/`: здесь `AGENTS.md` и `spec/`, DSH подхватывает этот файл. Из корня хаба ведётся управление хабом; если сессия открыта там, прочитай этот файл явно.
- Открывать DSH в code-репозитории не нужно: его `.git` становится корнем, и `AGENTS.md` из контейнера не загрузится. Если DSH открыт там, читай `projects/yet-another-cpp-utils/AGENTS.md` явно.
- Код, тесты и README меняй в code-репозитории `projects/yet-another-cpp-utils/yet-another-cpp-utils/`; git-команды для него выполняй с его cwd.
- OpenSpec-команды выполняй с `--store yet-another-cpp-utils` из контейнера, корня хаба или cwd code-репозитория. Без `--store` внутри хаба OpenSpec найдёт корневой `openspec/` хаба, а не store.
- Перед записью проверь `openspec list --store yet-another-cpp-utils --json`: `root.path` должен указывать на `projects/yet-another-cpp-utils/spec`, `root.store_id` = `yet-another-cpp-utils`.

## Правила

- Отвечай пользователю на языке его сообщения (обычно по-русски).
- Артефакты и документация — на русском; код, идентификаторы и commit messages — на английском.
- Имена — kebab-case. Change-id — `<verb>-<object>` (например, `add-rate-limit`); capability — локальное имя (`core`, `parser`).
- Не трогай секреты и не делай `git commit` / `git push` без явной просьбы пользователя.
- Все изменения в `main` — только через отдельную ветку и pull request (MR) с ревью пользователя. Не коммить напрямую в `main` и не мержить PR без явного согласия.
- Все MR вливаются только через **squash merge** (GitHub «Squash and merge»); merge-коммиты и rebase запрещены.
- Не добавляй зависимости без необходимости; если добавил — объясни, зачем.
- Исключения и RTTI запрещены: API и реализация — `noexcept`, без `throw`; библиотеки собираются с `-fno-exceptions -fno-rtti`.
- Заголовки проекта `yautils/...` подключай через угловые скобки: `#include <yautils/...>`, не через кавычки.
- В каждом заголовке держи все внутренние детали в одном блоке `namespace details { ... }`; не открывай `namespace details` повторно. Если определению детали нужен завершённый публичный тип, объяви функцию в этом блоке, а определи позже как `details::...` без нового блока.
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
- Всегда с `--store yet-another-cpp-utils`: `openspec list --store yet-another-cpp-utils --json`, `openspec validate --all --store yet-another-cpp-utils` — из контейнера, корня хаба или cwd code-репозитория. Без `--store` внутри хаба OpenSpec найдёт корневой `openspec/` хаба.
- `openspec validate --all --store yet-another-cpp-utils` должен проходить; после архивации — тоже.
- Постоянная спека — `projects/yet-another-cpp-utils/spec/openspec/specs/<capability>/spec.md`; `design.md` живёт только в change.
- Сгенерированные `openspec-*` скиллы в `projects/yet-another-cpp-utils/.agents/skills/` не правь вручную.

## Перед ответом «готово»

1. Пройдены проверки из `## Checks` README code-репозитория (или честно сказано, что их нет).
2. `openspec validate --all --store yet-another-cpp-utils` проходит, если менялись спеки или change.
3. `git diff` просмотрен в code-репозитории и в хабе (`AGENTS.md`, `spec/`); лишние файлы не затронуты.
4. В ответе: что изменено, чем проверено, что осталось открытым.
