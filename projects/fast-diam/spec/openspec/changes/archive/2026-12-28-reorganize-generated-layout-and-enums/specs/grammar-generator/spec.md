## MODIFIED Requirements

### Requirement: Spec-derived reviewable grammar input

Генератор SHALL читать только ревьюируемые текстовые файлы: CCF-блоки, каталог AVP и каталог enum-значений, извлечённые из официальных RFC/3GPP, с указанием документа, версии и раздела. Он SHALL NOT читать PDF напрямую и SHALL NOT требовать рукописную TOML-схему. Каждый AVP SHALL иметь code, vendor, имя, wire-тип и AVP Flag rules (`Must`/`May`/`Should not`/`Must not`).

#### Scenario: Missing source reference
- **WHEN** определение AVP, CCF-блок или запись enum-значений не содержит ссылки на документ, версию и раздел
- **THEN** генератор сообщает ошибку грамматики до записи файлов

#### Scenario: Day-Of-Week-Mask is a bitmask
- **WHEN** в каталоге AVP `Day-Of-Week-Mask` имеет wire-тип `Unsigned32` (RFC 5777 §4.2.4)
- **THEN** генератор не создаёт для него enum-тип, а создаёт обычный AVP типа `Unsigned32`

### Requirement: Generated header layout and flat namespace

Генератор SHALL раскладывать AVP и message-заголовки по публичному пути `fastdiam/messages/<source>/` (физически `include/fastdiam/messages/<source>/`): один `avps.hpp` на источник и отдельный файл на message. Отдельной `fastdiam/avps/` SHALL NOT быть. Все сгенерированные типы SHALL оставаться в плоском `namespace fastdiam`.

#### Scenario: S6a/S6d messages and shared AVPs
- **WHEN** генератор обрабатывает текущий срез TS 29.272
- **THEN** ULR и ULA находятся в `fastdiam/messages/ts29272/ulr.hpp` и `.../ula.hpp`, RFC-AVP — в `fastdiam/messages/rfc6733/avps.hpp`, TS-AVP — в `fastdiam/messages/ts29272/avps.hpp`, а типы доступны как `fastdiam::Ulr`, `fastdiam::Ula`, `fastdiam::SessionId`. Message-заголовок не включает `core/decode.hpp` или `core/encode.hpp`.

#### Scenario: Registry is user-composed
- **WHEN** сгенерированные сообщения используются с `decode`
- **THEN** генератор не выпускает `S6aRegistry`, а пользователь собирает `MessageRegistry<Ula, Ulr>` сам.

#### Scenario: Deterministic multi-file check
- **WHEN** запущен `--check` и хотя бы один ожидаемый файл отсутствует, отличается или появился лишний сгенерированный заголовок
- **THEN** `--check` завершается ненулевым кодом с перечнем расхождений.

### Requirement: Generated AVP headers include cross-file Grouped dependencies

Сгенерированный AVP-заголовок SHALL включать заголовки других сгенерированных файлов, которые определяют AVP, используемые в его `Grouped`-полях (включая транзитивно вложенные `Grouped`). Собственный заголовок SHALL NOT включаться. Include-директивы SHALL быть детерминированно отсортированы.

#### Scenario: Grouped AVP references an AVP from another generated header
- **WHEN** `Grouped` AVP из `fastdiam/messages/ts29272/avps.hpp` содержит поле AVP из `fastdiam/messages/rfc6733/avps.hpp`
- **THEN** сгенерированный `ts29272/avps.hpp` содержит `#include <fastdiam/messages/rfc6733/avps.hpp>` и не содержит собственный include.

#### Scenario: Nested cross-file dependency is included
- **WHEN** Grouped-поле ссылается на Grouped из другого файла, который ссылается на AVP из третьего файла
- **THEN** заголовок-потребитель включает оба transitive-заголовка без циклов.

#### Scenario: Same-file dependency is not self-included
- **WHEN** все AVP Grouped-поля определены в том же файле
- **THEN** собственный заголовок не включается, а остальные include-директивы детерминированно отсортированы.

## ADDED Requirements

### Requirement: Enumerated AVP values are generated from a reviewed catalog

Каждый Enumerated AVP SHALL получать все значения из `generator/sources/s6a-enumerations.json`; пустой `enum class` SHALL NOT генерироваться. Каталог SHALL задавать source, имя, uint32-value и label каждого члена; генератор SHALL проверять полноту AVP, уникальность имён и значений до записи.

#### Scenario: Auth-Session-State values
- **WHEN** сгенерирован `AuthSessionStateEnum`
- **THEN** он содержит `StateMaintained = 0` и `NoStateMaintained = 1`.

#### Scenario: Delegated RAT-Type values
- **WHEN** сгенерирован `RatTypeEnum` по TS 29.212
- **THEN** он содержит все 37 значения, включая `Eutran = 1004`, `EutranNbIot = 1005`, `Nr = 1006` и `Ehrpd = 2003`.

#### Scenario: Context-dependent Report-Interval
- **WHEN** сгенерирован `ReportIntervalEnum`
- **THEN** он содержит `Value0 = 0`…`Value14 = 14`, а комментарий `Value0` указывает `UMTS 250 ms; LTE/NR 120 ms`.

#### Scenario: Missing catalog entry blocks generation
- **WHEN** Enumerated AVP отсутствует в каталоге или каталог содержит лишний/некорректный AVP
- **THEN** генератор сообщает `GrammarError` до записи сгенерированных файлов.
