# Proposal

## Why

У `staticHash` публичные имена `makeMap` и `maxKeys` лежат прямо в `yautils`, хотя библиотека называется `staticHash`; это затрудняет обнаружение API по имени библиотеки. При этом `maxKeys` и `makeMap` — не отдельные сущности, а части одного статического API, поэтому дробить библиотеку на несколько публичных заголовков не нужно. Поведение самой таблицы менять не требуется; вне рамок — новые алгоритмы, форматы таблиц и обратная совместимость старых имён.

## What Changes

- **BREAKING** Перенести публичный API в namespace `yautils::staticHash`: `yautils::staticHash::makeMap` и `yautils::staticHash::maxKeys`; внутренние детали — в `yautils::staticHash::details` вместо `yautils::staticHashDetail`.
- **BREAKING** Оставить один публичный заголовок библиотеки — `libs/staticHash/include/yautils/staticHash/map.hpp` — вместо прежнего `include/yautils/staticHash.hpp`. В нём по-прежнему объявлены одновременно `maxKeys` и `makeMap`; отдельные `maxKeys.hpp` и `makeMap.hpp` не вводятся.
- Обновить include-пути и квалифицированные имена во всех тестах, compile-fail-примерах, install-consumer, README, `libs/README.md`, корневом README и lint-списках CI. Алгоритм, диагностики и поведение lookup не меняются.

## Capabilities

### New Capabilities

- `none`

### Modified Capabilities

- `static-hash`: публичное пространство имён, путь публичного заголовка и ссылки на `makeMap`/`maxKeys` переносятся в `yautils::staticHash`; поведение построения и поиска сохраняется.

## Impact

- Затронуты все потребители `yautils::makeMap`, `yautils::maxKeys`, `yautils::staticHashDetail` и `yautils/staticHash.hpp` в репозитории; внешние потребители должны обновить include и namespace.
- Меняются `libs/staticHash` (публичный заголовок, README, тесты), `tests/installConsumer/main.cpp`, корневой `README.md`, `.github/workflows/ci.yml` и `libs/README.md`. CMake-цель `cpp_utils::staticHash` и её зависимости сохраняются.
- Внешних зависимостей нет; C++20 и `-fno-exceptions -fno-rtti` сохраняются.
