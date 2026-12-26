# build Specification

## Purpose

Публиковать под-библиотеки как согласованные CMake-цели и пакетный export для потребителей.

## Requirements

### Requirement: Public CMake target namespace

Каждая библиотека SHALL быть доступна потребителю как CMake-цель `yautils::<name>` после `find_package(cpp_utils CONFIG REQUIRED)` или `add_subdirectory`. Экспортируемый пакет SHALL использовать то же пространство имён. Cache-переменные и внутренние helper-имена MAY оставаться с префиксом `CPP_UTILS_*`/`cpp_utils_*`.

#### Scenario: Linking by namespaced target
- **WHEN** потребитель линкует `yautils::expected` после `find_package(cpp_utils CONFIG REQUIRED)`
- **THEN** include paths, C++20 и compile options приходят из interface-цели

#### Scenario: Installed export uses the same namespace
- **WHEN** проект установлен и подключён через `find_package(cpp_utils CONFIG REQUIRED)`
- **THEN** экспортированные цели называются `yautils::<name>`, а не `cpp_utils::<name>`
