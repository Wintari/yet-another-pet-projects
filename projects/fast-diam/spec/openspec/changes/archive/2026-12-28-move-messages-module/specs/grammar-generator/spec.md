## MODIFIED Requirements

### Requirement: Generated header layout and flat namespace

Генератор SHALL писать AVP и message-заголовки в `messages/include/fastdiam/messages/<source>/` (include-корень модуля `messages`): один `avps.hpp` на источник и отдельный файл на message. Публичный include-путь — `<fastdiam/messages/...>`. Отдельной `fastdiam/avps/` SHALL NOT быть. Все типы SHALL оставаться в плоском `namespace fastdiam`.

#### Scenario: S6a/S6d messages and shared AVPs
- **WHEN** генератор обрабатывает текущий срез TS 29.272
- **THEN** ULR и ULA находятся в `fastdiam/messages/ts29272/ulr.hpp` и `.../ula.hpp`, RFC-AVP — в `fastdiam/messages/rfc6733/avps.hpp`, TS-AVP — в `fastdiam/messages/ts29272/avps.hpp`, а типы доступны как `fastdiam::Ulr`, `fastdiam::Ula`, `fastdiam::SessionId`. Message-заголовок не включает `core/decode.hpp` или `core/encode.hpp`.

#### Scenario: Messages module includes
- **WHEN** code repository configured after generation
- **THEN** generated files read from `messages/include/fastdiam/messages/...`, CMake include root is `messages/include`, and generator default `--out` is `fast-diam/messages/include`.

#### Scenario: Registry is user-composed
- **WHEN** сгенерированные сообщения используются с `decode`
- **THEN** генератор не выпускает `S6aRegistry`, а пользователь собирает `MessageRegistry<Ula, Ulr>` сам.

#### Scenario: Deterministic multi-file check
- **WHEN** запущен `--check` и хотя бы один ожидаемый файл отсутствует, отличается или появился лишний сгенерированный заголовок
- **THEN** `--check` завершается ненулевым кодом с перечнем расхождений.
