# AGENTS.md

Это `AGENTS.md` пет-проекта fastDiam в контейнере `projects/fast-diam/` хаба yet-another-pet-projects. Работай с AI из контейнера: здесь `AGENTS.md` и `spec/`, и DSH подхватывает этот файл. В code-репозитории `AGENTS.md` нет; если DSH открыт там, прочитай `projects/fast-diam/AGENTS.md` явно. Прямые указания пользователя важнее.

## Где что лежит

Пути ниже — от корня хаба `yet-another-pet-projects` (на этой машине `D:\Desktop\yet-another-pet-projects`).

- `projects/fast-diam/fast-diam/` — code-репозиторий: код, тесты и `README.md` с разделом `## Checks`. Это отдельный Git-репозиторий.
- `projects/fast-diam/spec/` — OpenSpec store с id `fast-diam`: `spec/openspec/{config.yaml,specs,changes}` и `spec/.openspec-store/store.yaml`.
- `projects/fast-diam/AGENTS.md` — этот файл.
- `projects/fast-diam/.agents/skills/` — сгенерированные проектные OpenSpec-скиллы (не редактируй их вручную).
- В code-репозитории `projects/fast-diam/fast-diam/` нет каталога `openspec/` — только код, тесты и README.

## Что это

Один независимый пет-проект из хаба yet-another-pet-projects: C++20-библиотека Diameter с типизированными сообщениями, декодером/энкодером, корневым роутингом и генератором C++-структур из грамматики.

Статус — `design`. Поведение и публичный C++-контракт фиксируются в OpenSpec change `design-diameter-codec` до появления кода. Стек: C++20, CMake ≥3.26, Python ≥3.11 для генератора (только стандартная библиотека, если не согласовано иное). Переиспользуемые утилиты — `yautils::expected` и `yautils::allocators` из yet-another-cpp-utils; остальные кандидаты перечислены в design change.

Перед работой прочитай `README.md` code-репозитория (особенно раздел `## Checks`), релевантные спеки в `projects/fast-diam/spec/openspec/specs/` и активные changes в `projects/fast-diam/spec/openspec/changes/`.

## Организация работы

- Работа с AI над проектом — из контейнера `projects/fast-diam/`: здесь `AGENTS.md` и `spec/`, DSH подхватывает этот файл. Из корня хаба ведётся управление хабом; если сессия открыта там, прочитай этот файл явно.
- Открывать DSH в code-репозитории не нужно: его `.git` становится корнем, и `AGENTS.md` из контейнера не загрузится. Если DSH открыт там, читай `projects/fast-diam/AGENTS.md` явно.
- Код, тесты и README меняй в code-репозитории `projects/fast-diam/fast-diam/`; git-команды для него выполняй с его cwd.
- OpenSpec-команды выполняй с `--store fast-diam` из контейнера, корня хаба или cwd code-репозитория. Без `--store` внутри хаба OpenSpec найдёт корневой `openspec/` хаба, а не store.
- Перед записью проверь `openspec list --store fast-diam --json`: `root.path` должен указывать на `projects/fast-diam/spec`, `root.store_id` = `fast-diam`.

## Правила

- Отвечай пользователю на языке его сообщения (обычно по-русски).
- Артефакты и документация — на русском; код, идентификаторы и commit messages — на английском.
- Имена — kebab-case. Change-id — `<verb>-<object>` (например, `design-diameter-codec`); capability — локальное имя.
- Не трогай секреты и не делай `git commit` / `git push` без явной просьбы пользователя.
- Все изменения в `main` — только через отдельную ветку и pull request (MR) с ревью пользователя. Не коммить напрямую в `main` и не мержить MR без явного согласия.
- Все MR вливаются только через **squash merge** (GitHub «Squash and merge»); merge-коммиты и rebase запрещены.
- Не добавляй зависимости без необходимости; если добавил — объясни, зачем. Сначала используй возможности yet-another-cpp-utils; новый utils согласуй с пользователем.
- Исключения и RTTI запрещены: API и реализация — `noexcept`, без `throw`; библиотеки собираются с `-fno-exceptions -fno-rtti`.
- Заголовки проекта `fastdiam/...` подключай через угловые скобки: `#include <fastdiam/...>`, не через кавычки.
- В каждом заголовке держи все внутренние детали в одном блоке `namespace details { ... }`; не открывай `namespace details` повторно. Если определению детали нужен завершённый публичный тип, объяви функцию в этом блоке, а определи позже как `details::...` без нового блока.
- Имена в C++: camelCase для функций, переменных, файлов и папок; CamelCase для типов; snake_case запрещён. Исключения для имён файлов/папок — только конвенционные (`CMakeLists.txt`, `README.md`, `.github/`, OpenSpec change-id, внешние skill-имена и устанавливаемые CMake package-файлы) и служебные имена контейнера (`AGENTS.md`, `spec/`, `.agents/`). Для Python-кода приоритет PEP 8: модули, функции, переменные, методы и поля — snake_case; типы — PascalCase; правило camelCase на Python не распространяется. Шаблонные параметры — значащие (`ValueT`, `ErrorT`, не `T`/`E`). Логические операторы — `and`, `or`, `not`; `&&` только для rvalue-ссылок.
- Держи изменение в рамках проекта: код — в code-репозитории, спеки — в store контейнера; всё нужное для проекта должно быть в них.

## OpenSpec

- **Порядок работы: spec → test → code.** Сначала зафиксируй требуемое поведение в спеке, затем добавь/обнови тест, и только потом код. Не начинать с реализации без спеки и теста.
- Мелкие правки без изменения поведения — напрямую, change не заводи.
- Нетривиальные изменения поведения — через OpenSpec store `fast-diam` (id store совпадает со slug; локального `openspec/` в code-репозитории нет):
  1. `/openspec-explore` — если идея или требования неясны.
  2. `/openspec-propose <change-id>` — proposal, delta-спеки, design, tasks. Код на этом шаге не меняется.
  3. Покажи пользователю план и дождись согласия; правки плана — `/openspec-update-change <change-id>`.
  4. `/openspec-apply-change <change-id>` — иди по `tasks.md`, отмечай чекбоксы; отклоняться от спеки без обновления change нельзя.
  5. Проверки → `/openspec-verify-change <change-id>` → `/openspec-archive-change <change-id>`.
- Всегда с `--store fast-diam`: `openspec list --store fast-diam --json`, `openspec validate --all --store fast-diam` — из контейнера, корня хаба или cwd code-репозитория.
- Постоянная спека — `projects/fast-diam/spec/openspec/specs/<capability>/spec.md`; `design.md` живёт только в change.

## Перед ответом «готово»

1. Пройдены проверки из `## Checks` README code-репозитория (или честно сказано, что их нет).
2. `openspec validate --all --store fast-diam` проходит, если менялись спеки или change.
3. `git diff` просмотрен в code-репозитории и в хабе; лишние файлы не затронуты.
4. В ответе: что изменено, чем проверено, что осталось открытым.