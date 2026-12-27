# Proposal

## Why

`avpTests.cpp` использует 37 runtime-`assert`, которые исчезают при `NDEBUG`; остальные тесты проверяют коды возврата без полезной диагностики. Выбран GoogleTest: проверки активны в Release и дают файл/строку/выражение при падении.

## What Changes

- Добавить GoogleTest через FetchContent с закреплённым тегом и связать тестовые таргеты с `GTest::gtest_main`.
- Перевести все тестовые TU на `TEST(...)`: `assert` → `ASSERT_*`/`EXPECT_*`, числовые `return N` → gtest failure с сохранением прежней логики.
- Сохранить имена ctest-таргетов и набор 10 исполняемых файлов.
- Проверить сборку и прогон в Debug, ASan и Release (NDEBUG).

## Capabilities

### New Capabilities

Нет (только тестовая инфраструктура).

### Modified Capabilities

Нет (поведение библиотеки не меняется; `skip_specs: true`).

## Impact

`CMakeLists.txt`, `core/tests/CMakeLists.txt`, `generated/tests/CMakeLists.txt`, тестовые `.cpp`. Новая dev-зависимость — GoogleTest v1.18.0, закреплена в CMake.