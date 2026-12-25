# Tasks

## 1. staticHash API layout

- [x] 1.1 Обновить `libs/staticHash/tests/staticHashTests.cpp`: включить новый единый `yautils/staticHash/map.hpp`, заменить `yautils::makeMap` на `yautils::staticHash::makeMap`, `yautils::maxKeys` на `yautils::staticHash::maxKeys`, а `yautils::staticHashDetail` на `yautils::staticHash::details`; проверить, что до следующего шага сборка падает из-за отсутствующего нового заголовка.
- [x] 1.2 Перенести единый публичный заголовок в `libs/staticHash/include/yautils/staticHash/map.hpp`, сохранив в нём и `maxKeys`, и `makeMap` (это части одного API, а не отдельные сущности); перенести публичные и внутренние имена в `yautils::staticHash` и `yautils::staticHash::details`, удалить старый `yautils/staticHash.hpp` и убедиться, что `map.hpp` даёт оба публичных имени.
- [x] 1.3 Обновить все `libs/staticHash/tests/compileFail/*.cpp` на новый include и namespace; проверить, что существующие ожидаемые диагностики по-прежнему проходят все compile-fail тесты.
- [x] 1.4 Обновить `tests/installConsumer/main.cpp`, README библиотеки, корневой README и lint-списки `.github/workflows/ci.yml`; проверить сборку install consumer, форматирование и отсутствие старых имён или include-путей в репозитории.
- [x] 1.5 Выполнить локальные проверки в MSYS2 clang64: полный build, `ctest --test-dir build-static-hash --output-on-failure`, `clang-format --dry-run -Werror`, `clang-tidy --warnings-as-errors=*`, `python runCppcheck.py --build-dir build-static-hash`, компиляцию TU, использующего `makeMap` и `maxKeys` только через `yautils/staticHash/map.hpp`, затем `openspec validate --all --store yet-another-cpp-utils`.
- [x] 1.6 Закоммитить изменение в отдельной ветке от main, отправить в origin, открыть отдельный MR и подтвердить, что зелёные оба CI job и PR содержит только staticHash-рефакторинг.

## Workflow follow-up

- После ревью и принятия MR архивировать изменение и проверить постоянную спеку static-hash.
- Не смешивать этот MR с MR allocation primitives; следующий MR intrusivePtr начинается после отдельного согласования.
