# Spec Delta

## ADDED Requirements

### Requirement: Generated header layout and flat namespace

Генератор SHALL раскладывать вывод по `fastdiam/avps/...` (общий AVP-словарь по источнику) и `fastdiam/messages/...` (сообщения по приложению/TS), без сегмента `generated` в публичном include-пути. Все сгенерированные типы SHALL находиться в плоском `namespace fastdiam`, а не в namespace, зеркалирующих подпапки. Message-заголовок SHALL содержать только сообщения выбранного command-файла и SHALL NOT включать `core/decode.hpp` или `core/encode.hpp`.

#### Scenario: S6a/S6d messages and shared AVPs
- **WHEN** генератор обрабатывает текущий срез TS 29.272
- **THEN** ULR и ULA находятся в `fastdiam/messages/3gpp/ts29272/ulr.hpp` и `.../ula.hpp`, общие RFC-AVP — в `fastdiam/avps/ietf/base.hpp`, TS-AVP — в `fastdiam/avps/3gpp/ts29272.hpp`, а типы доступны как `fastdiam::Ulr`, `fastdiam::Ula`, `fastdiam::SessionId`.

#### Scenario: Registry is user-composed
- **WHEN** сгенерированные сообщения используются с `decode`
- **THEN** генератор не выпускает `S6aRegistry`, а пользователь собирает `MessageRegistry<Ula, Ulr>` сам.

#### Scenario: Deterministic multi-file check
- **WHEN** запущен `--check` и хотя бы один ожидаемый файл отсутствует, отличается или появился лишний сгенерированный заголовок
- **THEN** `--check` завершается ненулевым кодом с перечнем расхождений.
