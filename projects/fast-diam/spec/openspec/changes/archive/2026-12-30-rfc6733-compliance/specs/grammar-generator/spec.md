## ADDED Requirements

### Requirement: CCF PXY metadata

Парсер message CCF SHALL распознавать токен PXY в Diameter Header и SHALL сохранять его в MessageSpec. Генератор SHALL передавать bool-параметр proxiableAllowed в Message alias.

#### Scenario: PXY required by CCF
- **WHEN** message CCF header содержит PXY
- **THEN** generated Message alias has proxiableAllowed true

### Requirement: Generic RFC 6733 error-answer generation

Для каждого Request-binding SHALL генерироваться `<ShortName>ErrorAnswer` (`Message<ErrorAnswerData, same app-id, same code, Error>`), а также общий `fastdiam::common::ErrorAnswerData` с полями RFC 6733 §7.2 (`0*1 Session-Id`, Origin-Host, Origin-Realm, Result-Code, optional Origin-State-Id, Error-Message, Error-Reporting-Host, Failed-AVP, Experimental-Result, repeated Proxy-Info; wildcard AVP остаётся source-only и не эмитится). ErrorAnswerData SHALL генерироваться отдельным header. Остальные сообщения registry не расширяют автоматически: пользователь добавляет ErrorAnswer-тип в MessageRegistry.

#### Scenario: E=1 answer route exists
- **WHEN** MessageRegistry включает ErrorAnswer alias для command code/app-id
- **THEN** decode of a valid E=1 answer (same code) returns that message type

### Requirement: RFC source fidelity

`Proxy-Info` SHALL содержать trailing *[ AVP ]; source citations SHALL указывать на определяющие разделы RFC 6733, а не §4.2. Wildcard остаётся source-only marker и не становится generated field.

#### Scenario: Proxy-Info keeps the RFC wildcard
- **WHEN** parse_source читает group `Proxy-Info` из rfc6733.md
- **THEN** последнее поле CCF — repeated `AVP`, а generated Data по-прежнему не содержит wildcard-поля
