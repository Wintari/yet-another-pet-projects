# Proposal

## Why

Аудит выявил подтверждённые дефекты и формальный долг: `CPP_UTILS_REFLECT_MAX_FIELDS` принимает значение, на котором ломается собственный набор тестов; `staticHash` требует от `ValueT` default-construction и copy-операций, хотя таблица только хранит указатели; `reflect` не отсекает неклассовые входы через constraints, а его compile-fail пробы не получают конфигурацию из настоящей цели. Также требуется перевести публичные CMake-цели на `yautils::<name>` и упростить документацию и внутреннюю форму без изменения поведения.

## What Changes

- `staticHash`: `ValueT` должен быть только structural literal type; требования default-constructible/copyable/copy-assignable и constexpr-проба этих операций убраны. `hasDuplicateKeys` проверяет только ключи.
- `reflect`: лимит полей остаётся произвольным положительным числом; over-limit compile-fail пробы генерируются из `MAX_FIELDS + 1`, тесты учитывают лимит. Публичные entry points получают requires-ограничение на class aggregate (и на допустимый индекс); невалидные неклассовые типы больше не дают ложных срабатываний `requires`.
- `reflect`: compile-fail тесты используют реальные CMake-цели и унаследованные flags/defines; это убирает ручное дублирование параметров компиляции.
- CMake: публичные alias/export-цели называются `yautils::<name>` (пакет по-прежнему `find_package(cpp_utils)`).
- `allocators`: проверки размера/выравнивания `FreeBlock` выражены через `sizeof(details::FreeBlock)`/`alignof(...)`; внутренние `ArenaGeometry`/`ArenaSource` (из предыдущего принятого упрощения) входят в этот change как сопутствующая форма.
- `.clang-tidy`: возвращены `bugprone-use-after-move`, `clang-analyzer-cplusplus.Move`, `clang-analyzer-cplusplus.NewDelete`; намеренные moved-from проверки в тестах помечены точечными NOLINT.
- Формальные упрощения: именованные concept-условия для monadic-перегрузок `Expected`, свёрнутые index-sequence helper-шаблоны `reflect`, `BuildPlan` целиком в `staticHash`, общий helper в resolver-check скрипте, одна строка диагностики `reflect` через переменную; README переписаны под использование/возможности/ограничения.

## Capabilities

### New Capabilities

- `cmake-targets`: контракт публичных CMake-целей `yautils::<name>` и экспорта пакета.

### Modified Capabilities

- `static-hash`: требования к типам значений.
- `reflect`: произвольный лимит полей и constraint-поведение публичных entry points.

## Impact

Код и тесты code-репозитория; скрипты проверок; README библиотек; CI-конфигурация. Публичный C++ API не меняется. Меняется условие участия невалидных типов в overload resolution (становится constraint failure) и снимаются лишние требования к `ValueT`; это отражено в delta-спеках.
