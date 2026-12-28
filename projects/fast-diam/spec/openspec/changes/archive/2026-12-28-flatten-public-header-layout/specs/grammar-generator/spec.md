## MODIFIED Requirements

### Requirement: Generated header layout and flat namespace

Генератор SHALL писать AVP-заголовки в `fastdiam/avps/<source>/avps.hpp`, message-заголовки — в `fastdiam/messages/<source>/<message>.hpp`; ядро уже лежит в `fastdiam/core/`. `fastdiam/` в корне репозитория — единственный build include root, без модульных `*/include`. Публичные include-пути — `<fastdiam/avps/...>` и `<fastdiam/messages/...>`. CMake SHALL иметь BUILD_INTERFACE = корень репозитория, INSTALL_INTERFACE = ${CMAKE_INSTALL_INCLUDEDIR} и install SHALL раскладывать заголовки в `include/fastdiam/`. Все типы SHALL оставаться в плоском `namespace fastdiam`.

#### Scenario: S6a/S6d messages and shared AVPs
- **WHEN** генератор обрабатывает текущий срез TS 29.272
- **THEN** ULR и ULA находятся в `fastdiam/messages/ts29272/ulr.hpp` и `.../ula.hpp`, RFC-AVP — в `fastdiam/avps/rfc6733/avps.hpp`, TS-AVP — в `fastdiam/avps/ts29272/avps.hpp`, а типы доступны как `fastdiam::Ulr`, `fastdiam::Ula`, `fastdiam::SessionId`. Message-заголовок не включает `core/decode.hpp` или `core/encode.hpp`.

#### Scenario: Messages module includes
- **WHEN** code repository is configured after generation
- **THEN** CMake include root — корень репозитория (единственный), generator default `--out` — `fast-diam`, а отдельного `--avps-out` нет.

#### Scenario: Registry is user-composed
- **WHEN** сгенерированные сообщения используются с `decode`
- **THEN** генератор не выпускает `S6aRegistry`, а пользователь собирает `MessageRegistry<Ula, Ulr>` сам.

#### Scenario: Deterministic multi-file check
- **WHEN** запущен `--check` и хотя бы один ожидаемый файл отсутствует, отличается или появился лишний сгенерированный заголовок
- **THEN** `--check` завершается ненулевым кодом с перечнем расхождений.

#### Scenario: Installed headers use the include prefix
- **WHEN** выполнен `cmake --install` во временный prefix
- **THEN** заголовки находятся в `<prefix>/include/fastdiam/core`, `.../include/fastdiam/avps` и `.../include/fastdiam/messages`, а не в корне prefix.
