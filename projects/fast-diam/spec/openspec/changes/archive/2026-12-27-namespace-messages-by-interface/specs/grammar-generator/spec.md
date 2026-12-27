# Spec Delta

## REMOVED Requirements

### Requirement: Generated header layout and flat namespace

**Reason**: заменено разбиением сообщений по интерфейсным группам и namespaces сообщений; AVP остаётся плоским общим словарём.

**Migration**: message-типы переезжают в `fastdiam::<interfaceGroup>` и `fastdiam/messages/<interfaceGroup>/`; AVP и их пути/namespace не меняются.

## ADDED Requirements

### Requirement: Generated header layout and interface namespaces

Генератор SHALL раскладывать AVP по `fastdiam/avps/...`, а message-заголовки — по интерфейсным группам `fastdiam/messages/<interfaceGroup>/<message>.hpp`, без `generated` в include-пути. AVP-типы SHALL находиться в `namespace fastdiam`, message-типы — в `fastdiam::<interfaceGroup>`. Имя группы — lowerCamel без подчёркиваний; парные интерфейсы используют одну группу.

#### Scenario: S6a/S6d interface pair
- **WHEN** генератор обрабатывает текущий срез TS 29.272
- **THEN** ULR и ULA находятся в `fastdiam/messages/s6aS6d/ulr.hpp` и `.../ula.hpp`, message-типы доступны как `fastdiam::s6aS6d::Ulr`/`Ula`, а общие AVP остаются в `namespace fastdiam` и путях `fastdiam/avps/...`.

#### Scenario: Message header dependencies
- **WHEN** сгенерирован message-заголовок
- **THEN** он включает только нужные AVP и `core/message.hpp`, но не `core/decode.hpp` или `core/encode.hpp`

#### Scenario: Registry is user-composed
- **WHEN** сгенерированные сообщения используются с `decode`
- **THEN** генератор не выпускает `S6aRegistry`, а пользователь собирает `MessageRegistry<s6aS6d::Ula, s6aS6d::Ulr>` сам.

#### Scenario: Deterministic multi-file check
- **WHEN** запущен `--check` и хотя бы один ожидаемый файл отсутствует, отличается или появился лишний сгенерированный заголовок
- **THEN** `--check` завершается ненулевым кодом с перечнем расхождений.
