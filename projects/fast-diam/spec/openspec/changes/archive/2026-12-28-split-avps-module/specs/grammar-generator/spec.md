## MODIFIED Requirements

### Requirement: Generated header layout and flat namespace

Генератор SHALL писать AVP-заголовки в `avps/include/fastdiam/avps/<source>/avps.hpp`, а message-заголовки — в `messages/include/fastdiam/messages/<source>/<message>.hpp`: это отдельные include-корни модулей `avps` и `messages`. Публичные include-пути — `<fastdiam/avps/...>` и `<fastdiam/messages/...>`. Все типы SHALL оставаться в плоском `namespace fastdiam`.

#### Scenario: S6a/S6d messages and shared AVPs
- **WHEN** генератор обрабатывает текущий срез TS 29.272
- **THEN** ULR и ULA находятся в `fastdiam/messages/ts29272/ulr.hpp` и `.../ula.hpp`, RFC-AVP — в `fastdiam/avps/rfc6733/avps.hpp`, TS-AVP — в `fastdiam/avps/ts29272/avps.hpp`, а типы доступны как `fastdiam::Ulr`, `fastdiam::Ula`, `fastdiam::SessionId`. Message-заголовок не включает `core/decode.hpp` или `core/encode.hpp`.

#### Scenario: Messages module includes
- **WHEN** code repository is configured after generation
- **THEN** CMake include-директории включают `messages/include` и `avps/include`, generator default `--out` — `fast-diam/messages/include`, а `--avps-out` — `fast-diam/avps/include`.

#### Scenario: Registry is user-composed
- **WHEN** сгенерированные сообщения используются с `decode`
- **THEN** генератор не выпускает `S6aRegistry`, а пользователь собирает `MessageRegistry<Ula, Ulr>` сам.

#### Scenario: Deterministic multi-file check
- **WHEN** запущен `--check` и хотя бы один ожидаемый файл отсутствует, отличается или появился лишний сгенерированный заголовок
- **THEN** `--check` завершается ненулевым кодом с перечнем расхождений.

### Requirement: Generated AVP headers include cross-file Grouped dependencies

Сгенерированный AVP-заголовок SHALL включать заголовки других сгенерированных файлов, которые определяют AVP, используемые в его `Grouped`-полях (включая транзитивно вложенные `Grouped`). Собственный заголовок SHALL NOT включаться. Include-директивы SHALL быть детерминированно отсортированы.

#### Scenario: Grouped AVP references an AVP from another generated header
- **WHEN** `Grouped` AVP из `fastdiam/avps/ts29272/avps.hpp` содержит поле AVP из `fastdiam/avps/rfc6733/avps.hpp`
- **THEN** сгенерированный `ts29272/avps.hpp` содержит `#include <fastdiam/avps/rfc6733/avps.hpp>` и не содержит собственный include.

#### Scenario: Nested cross-file dependency is included
- **WHEN** Grouped-поле ссылается на Grouped из другого файла, который ссылается на AVP из третьего файла
- **THEN** заголовок-потребитель включает оба transitive-заголовка без циклов.

#### Scenario: Same-file dependency is not self-included
- **WHEN** все AVP Grouped-поля определены в том же файле
- **THEN** собственный заголовок не включается, а остальные include-директивы детерминированно отсортированы.
