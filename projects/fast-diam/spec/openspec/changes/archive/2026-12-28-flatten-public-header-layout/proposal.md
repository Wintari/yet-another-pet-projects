## Why

Три модульных `*/include`-корня (``core/include``, ``avps/include``, ``messages/include``) дублируют `include/fastdiam` и заставляют CMake, генератор и потребителя знать три промежуточных корня. В репозитории нужен один путь, совпадающий с публичным include-путём, а префикс установки должен быть заботой install.

## What Changes

- Переместить `core/include/fastdiam/core` → `fastdiam/core`, `avps/include/fastdiam/avps` → `fastdiam/avps`, `messages/include/fastdiam/messages` → `fastdiam/messages`.
- CMake `fastdiamCore` и `fastdiamGenerated`: BUILD_INTERFACE = корень репозитория, INSTALL_INTERFACE = ${CMAKE_INSTALL_INCLUDEDIR}; install копирует `fastdiam/` в `include/fastdiam`.
- Generator: один `--out` — корень репозитория; `--avps-out` удаляется; `--check` сканирует generated-поддеревья `fastdiam/{avps,messages}`.
- Обновить roadmap и generator README; публичные include-директивы не меняются.

## Capabilities

### Modified Capabilities

- `grammar-generator`

## Impact

Меняются физические пути заголовков, CMake include roots, CLI генератора и документация. Breaking для `--avps-out`; публичные include-пути и C++ API не меняются.
