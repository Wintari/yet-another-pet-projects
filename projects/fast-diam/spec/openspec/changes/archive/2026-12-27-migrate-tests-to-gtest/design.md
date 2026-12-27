# Design

## Context

См. `proposal.md`. Тесты — самостоятельные исполняемые файлы с `int main`; CMake уже подтягивает `cpp_utils` через FetchContent. GoogleTest в тулчейне не установлен.

## Goals / Non-Goals

**Goals:** активные проверки в Release/NDEBUG, стандартная диагностика gtest, минимальная перестройка CMake.

**Non-Goals:** менять production-код/спеки; gmock; выделять отдельные тест-кейсы на каждую проверку; переносить тесты в один исполняемый файл.

## Decisions

### D1. Зависимость

`FetchContent_Declare(googletest ... GIT_TAG v1.18.0)` (закреплённый релиз), `BUILD_GMOCK=OFF`, `INSTALL_GTEST=OFF`; линковать `GTest::gtest_main`. Причина — явный выбор пользователя; gtest содержит собственную реализацию проверок, не зависящую от `NDEBUG`.

### D2. Структура тестов

В каждом тестовом файле `int main()` заменяется на один `TEST(<Name>, All)`. Сохраняем существующие helper-функции, static_asserts и тела проверок; числовые `return N;` заменяются на `FAIL() << "legacy exit code " << N;` (fatal failure в TEST), `return 0;` убирается. `assert(expr)` в `avpTests.cpp` заменяется на `ASSERT_TRUE(expr)` — поведение остановки при провале сохраняется, но проверка активна при NDEBUG.

### D3. CMake/CTest

Оставить по одному исполняемому файлу и `add_test` на файл; к `target_link_libraries` добавить `GTest::gtest_main`. `gtest_discover_tests` не вводим: TEST-кейс один на файл, детализация CTest не меняется.

### D4. Проверка Release

Дополнительно собрать конфигурацию `build-release` (`CMAKE_BUILD_TYPE=Release`) и прогнать ctest — проверить, что тесты больше не исчезают под NDEBUG.

### D5. Изоляция третьесторонних TU

GoogleTest добавляет в `compile_commands.json` два своих TU; `runClangTidy.py` и `runCppcheck.py` фильтруют записи с `_deps`, а clang-tidy получает `--exclude-header-filter=.*(_deps|googletest).*`, чтобы не применять проектный naming/style к заголовкам gtest. README упоминает новую dev-зависимость.

## Risks / Trade-offs

- Рост времени configure/build (FetchContent gtest) — ограничен одним dev-таргетом, в продакшен не входит.
- `-fno-exceptions -fno-rtti` на тестовых TU: gtest поддерживает эти режимы; проверить компиляцию/линковку на clang64. [При ошибке — локально отключить эти флаги только для тестового таргета, но не для fastdiam::core.]
- `FAIL()` вместо сравнения теряет конкретное выражение при падении старого кода — поэтому в новом тесте на cardinality уже используются `ASSERT_TRUE`/`EXPECT_*`; миграция сохраняет существующие проверки, не ухудшая их.