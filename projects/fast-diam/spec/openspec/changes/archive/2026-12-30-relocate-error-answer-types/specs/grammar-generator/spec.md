## MODIFIED Requirements

### Requirement: Generic RFC 6733 error-answer generation

Для каждого Answer-binding SHALL генерироваться error-тип с полным именем пары, в котором `Answer` заменён на `Error` (например `CapabilitiesExchangeAnswer` → `CapabilitiesExchangeError`, `ReAuthAnswer` → `ReAuthError`), а не короткое имя команды. Тип SHALL размещаться в заголовке парного Answer message (например `CapabilitiesExchangeError` — в `cea.hpp`, не в `cer.hpp`). Alias SHALL использовать общий `fastdiam::common::ErrorAnswerData`, тот же app-id/code, `MessageType::Error` и `proxiableAllowed=true`. Пара определяется по (interface, application-id, command code). Остальные сообщения registry не расширяют автоматически: пользователь добавляет error-тип в MessageRegistry.

#### Scenario: Error is declared in its Answer pair header
- **WHEN** generator emits `cea.hpp` for `CapabilitiesExchangeAnswer` with App-ID 0 and command 257
- **THEN** `cea.hpp` declares `CapabilitiesExchangeError`, while `cer.hpp` does not declare that Error alias

#### Scenario: E=1 answer route exists
- **WHEN** MessageRegistry включает error alias для command code/app-id
- **THEN** decode of a valid E=1 answer (same code) returns that message type

#### Scenario: All Answer bindings have a Request partner
- **WHEN** generator validates the grammar before emission
- **THEN** it passes for all 82 Answer bindings and every error alias sits in that Answer binding header