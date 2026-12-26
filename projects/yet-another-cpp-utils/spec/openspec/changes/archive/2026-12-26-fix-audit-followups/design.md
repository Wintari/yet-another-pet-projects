# Design

## Context

Аудит разделил находки на подтверждённые ошибки, формальные упрощения и хрупкие инварианты. Последние признаны не-проблемами, кроме проверок `FreeBlock`; удаление compile-time поиска `staticHash` и CMake-резолвера не входит в scope (меняет функциональность).

## Goals / Non-Goals

**Goals:** сохранить поведение валидных входов; сделать лимит `reflect` произвольным; убрать лишние ограничения `staticHash`; сделать constraint-поведение `reflect` предсказуемым; перевести публичные CMake-цели на `yautils::`; формально упростить код и документацию.

**Non-Goals:** менять алгоритм plan selection `staticHash`, удалять CMake-resolver/per-library options, ломать C++ API, вводить зависимости.

## Decisions

- **`reflect` limit pruebas генерируются.** `generateLimitTests.cmake` пишет `tooManyFields.cpp` и `tooManyRequiredFields.cpp` с `MAX_FIELDS + 1` полями в build-каталог; `cpp_utils_add_compile_fail_tests` получил `EXTRA_SOURCES`. `reflectTests.cpp` использует `YAUTILS_REFLECT_TEST_LIMIT` для условного включения тестов, требующих 2/3 полей; для лимита 1 остаётся минимальный набор.
- **Compile-fail через объектные цели.** `cpp_utils_add_compile_fail_tests` создаёт `OBJECT`-цель `EXCLUDE_FROM_ALL`, линкует её с `yautils::<name>` и регистрирует CTest, который запускает `cmake --build --target` через `runCompileFail.cmake`; тесты сериализуются `RESOURCE_LOCK`. Это даёт include/defines/flags из настоящей цели. Проверка теперь допускает любой compiler diagnostic (опционально substring), т.к. constraint failure больше не содержит «static assertion failed».
- **Constraints вместо static_assert для базовых невалидных входов.** В `reflect` добавлен `details::AggregateBody`; `fieldsCount`, `fields`, `FieldsTuple`, `FieldType`, `getField`, `forEachField`, `forEachFieldIndex` ограничены им; `getField`/`FieldType` также требуют `index < fieldsCount<Body>()`. Неподдерживаемые class-aggregate формы (array/reference/base/bitfield) по-прежнему дают `static_assert`. Цена — менее информативные сообщения для неклассовых типов/индекса; compile-fail пробы для них проверяют только факт ошибки (substring `fieldsCount`).
- **`staticHash` ValueT.** Удалены `SupportedValue` и `valueOperationsAreConstexpr`; дубликаты ищутся сортировкой массива ключей. Значение только читается через `const ValueT*`; structural literal type требуется языком для NTTP.
- **CMake namespace.** Алиас и install export используют `yautils::`; внутренние цели и helper-имена остаются `cpp_utils_*`, cache-переменные — `CPP_UTILS_*`; `find_package(cpp_utils CONFIG REQUIRED)` сохранён.
- **Форма.** Концепты `Expected*Call` заменяют повторяющиеся requires; `BuildPlan` используется как единый результат/параметр; index-sequence helper-ы свёрнуты в templated lambda; `runResolverChecks.cmake` получил helper; строки диагностики `reflect` вынесены в переменную. Попытка вынести общий probe-helper в `staticHash` отклонена: она увеличивала constexpr-шаги и ломала бюджет; оставлен только `BuildPlan`.

## Risks / Trade-offs

- Диагностика constraint failure менее специфична; compile-fail EXPECTED для шести случаев заменён на общий substring `fieldsCount`.
- `runCompileFail.cmake` теперь полагается на `cmake --build`; CTest пробы используют `RESOURCE_LOCK`, чтобы параллельный ctest не запускал Ninja одновременно.
- Добавлен CI-прогон reflect для лимитов 1, 8, 65; это увеличивает время CI.
