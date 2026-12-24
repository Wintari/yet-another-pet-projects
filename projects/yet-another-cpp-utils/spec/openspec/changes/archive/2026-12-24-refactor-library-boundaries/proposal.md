# Proposal

## Why

Публичный API трёх библиотек сейчас имеет разную форму, а внутренние решения `staticHash` и `reflect` протекают в сигнатуры и тесты. Нужно зафиксировать единые границы API и сборки до того, как появится больше потребителей и пока версия проекта 0.1.0. Вне рамок: новые возможности `expected`/`reflect`/`staticHash`, расширение набора поддерживаемых типов значений `staticHash` и перенос файлов OpenSpec/AGENTS — последний идёт отдельным изменением.

## What Changes

- **BREAKING:** перенести публичные имена `reflect` и `staticHash` в namespace `yautils`; вложенные `yautils::reflect` и `yautils::staticHash` больше не являются публичным API. У `Expected` namespace уже правильный.
- `staticHash`: убрать план раскладки из набора сырых template-параметров, свести формулу индекса/пробирования и расчёт размера к одному layout, отделить валидацию входа от построения. Вернуть прежнюю наблюдаемую семантику `makeMap`/`find`.
- **BREAKING:** зафиксировать `staticHash::maxKeys = 1024` в коде, убрать CMake-параметр `CPP_UTILS_STATIC_HASH_MAX_KEYS`; таблица числа попыток покрывает все допустимые `bit_ceil(N)`.
- Исправить спеку `static-hash`: значения остаются в объекте `entries`, таблица хранит только указатели на них (как уже реализовано), а не копирует значения.
- `Expected<void, ErrorT>::orElse`: не позволять результату иметь не-`void` value type и молча возвращать default-constructed значение на успехе; успех должен передваться только как успех `Expected<void, OtherErrorT>`.
- `reflect`: принимать visitor в `forEachFieldIndex` по forwarding reference и вызывать его как lvalue, не теряя изменения состояния lvalue-visitor’а.
- Централизовать `-fno-exceptions -fno-rtti` в `cpp_utils_library`; убрать предположение тестов о значениях лимитов по умолчанию; добавить установочный smoke-тест CMake-пакета и `.gitattributes` с LF.

## Capabilities

### New Capabilities


### Modified Capabilities

- `expected`: ограничения и семантика `Expected<void, ErrorT>::orElse`.
- `reflect`: публичные имена в `yautils`; передача visitor в `forEachFieldIndex`.
- `static-hash`: публичные имена в `yautils`; фиксированный максимум 1024; корректное описание хранения значений.

## Impact

Затрагиваются три публичных заголовка, их тесты и README, `libs/*/CMakeLists.txt`, корневой `cmake/cppUtils.cmake`, CI и документация. Ломаются имена `yautils::reflect::*`, `yautils::staticHash::*`, настройка `CPP_UTILS_STATIC_HASH_MAX_KEYS` и часть overload set `Expected<void, ErrorT>::orElse`; это допустимо для 0.1.0. Алгоритмы и layout данных `staticHash` не меняются по существу.