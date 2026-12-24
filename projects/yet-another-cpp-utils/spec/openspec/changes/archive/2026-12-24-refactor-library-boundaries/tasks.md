# Tasks

## 1. staticHash

- [x] 1.1 Ввести `TableLayout<KeyT, entryCount>` и один `EntryArrayTraits<EntriesT>`; перевести на них build, constructor и find, убрав дублирование формул. Проверка: grep не находит повторных `4 * std::bit_ceil`/`hashShiftFor`, проект собирается.
- [x] 1.2 Заменить таблицу с пятью template-параметрами на `PointerSwissMap<EntriesT, plan>`, разбить `makeMap` на validate/plan/makeTable и обновить белые ящики тестов. Проверка: ctest staticHash зелёный, таблица не требует ручного указания плана.
- [x] 1.3 Зафиксировать `yautils::maxKeys = 1024`; заменить `attemptBudget` таблицей для всех `bit_ceil(N)` до 1024; удалить CMake-опцию, compile definition и customLimit-тесты; обновить диагностику 1025 ключей. Проверка: сборка с `-DCPP_UTILS_STATIC_HASH_MAX_KEYS=64` больше не меняет `maxKeys`, ctest зелёный.
- [x] 1.4 Обновить README staticHash: namespace, фиксированный лимит, pointer-хранение, таблица attempts. Проверка: пример из README компилируется и все публичные упоминания используют `yautils::`.

## 2. Expected

- [x] 2.1 Добавить constraint на `Expected<void, ErrorT>::orElse`, допускающий только результат с `ValueType = void`; добавить compile-time и runtime сценарии. Проверка: попытка вернуть `Expected<std::string, int>` из `orElse` больше не участвует в overload resolution, тесты зелёные.
- [x] 2.2 Вынести повторяющиеся тела `map`/`mapError`/`andThen`/`orElse` в приватные helpers, сохранив публичные overloads и cvref-ограничения. Проверка: существующие и новые концепт-проверки проходят, тест `Expected` зелёный.
- [x] 2.3 Обновить README expected под новый контракт `Expected<void, ErrorT>::orElse` и актуальный namespace. Проверка: примеры и список API соответствуют заголовку.

## 3. Reflect

- [x] 3.1 Перенести публичные имена reflect в `yautils` и внутренние в `yautils::reflectDetail`; обновить generated namespace, тесты и README. Проверка: сборка и ctest reflect зелёные, старый публичный namespace не используется.
- [x] 3.2 Принимать visitor `forEachFieldIndex` по forwarding reference и вызывать его как lvalue; добавить тесты для stateful lvalue и move-only visitor. Проверка: новые static_assert/тесты зелёные.
- [x] 3.3 Сгруппировать проверку количества/поддержки агрегата в одном detail-слое и убрать разрыв вокруг `forwardField`; проверка: полный reflect ctest и compile-fail набор зелёные.
- [x] 3.4 Убрать зависимость тестов от `maxFields == 64` (включая 64-полевые блоки через `if constexpr`) и сохранить проверяемый кастомный лимит. Проверка: reflect unittest строится и проходит для дефолтного лимита и smoke-значения, отличного от 64.

## 4. Сборка и CI

- [x] 4.1 Перенести `-fno-exceptions -fno-rtti` в `cpp_utils_library` и удалить дубли из трёх libs CMakeLists. Проверка: compile_commands/флаги содержат опции для каждого target, сборка зелёная.
- [x] 4.2 Добавить `.gitattributes` с LF для текстовых файлов и проверить, что в новом checkout `clang-format --dry-run -Werror` проходит на Windows.
- [x] 4.3 Добавить install + `find_package(cpp_utils CONFIG REQUIRED)` consumer smoke в CMake/CI. Проверка: локально install/consumer собирается и запускается; CI job проходит.
- [x] 4.4 Обновить корневой README и CI под новый namespace, фиксированный staticHash-лимит и общие compile options. Проверка: `cmake`/`ctest`/`openspec validate --all` зелёные, grep не находит старых публичных namespace.

## 5. Интеграционная проверка

- [x] 5.1 Прогнать README Checks, `openspec validate --all`, `git diff --check` и просмотреть diff. Проверка: все проверки зелёные, в diff только запланированные файлы.

## Workflow follow-up

- После ревью применить/заархивировать change `refactor-library-boundaries`.
- Отдельным change перенести OpenSpec в приватный `yapp` и реорганизовать директории проекта; этот change не смешивается с кодом.
