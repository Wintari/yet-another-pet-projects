## MODIFIED Requirements

### Requirement: CCF PXY metadata

Парсер message CCF SHALL распознавать токен PXY в Diameter Header и SHALL сохранять его в MessageSpec. Генератор SHALL передавать пятым template-аргументом Message alias `ProxiablePolicy::Allowed` при наличии PXY и `ProxiablePolicy::NotAllowed` иначе.

#### Scenario: PXY required by CCF
- **WHEN** message CCF header содержит PXY
- **THEN** generated Message alias has ProxiablePolicy::Allowed

### Requirement: Generic RFC 6733 error-answer generation

Генератор SHALL выдавать один общий error-тип `fastdiam::any::ErrorAnswer` в `fastdiam/messages/ietf/any/errorAnswer.hpp` (namespace `fastdiam::any`) как `Message<ErrorAnswerData, AnyApplicationId, AnyCommandCode, MessageType::Error, ProxiablePolicy::Allowed>`. В том же заголовке и namespace SHALL быть объявлен `fastdiam::any::ErrorAnswerData`; он SHALL использоваться как Data этого message. `ErrorAnswer` SHALL использовать `MessageType::Error`, `AnyApplicationId`, `AnyCommandCode` и `ProxiablePolicy::Allowed`. Отдельный `fastdiam/messages/ietf/common/errorAnswerData.hpp` SHALL NOT генерироваться. Для отдельных Answer-binding SHALL NOT генерироваться `*Error`-алиасы в их заголовках.

#### Scenario: Error is declared in its Answer pair header
- **WHEN** generator emits `cea.hpp` for `CapabilitiesExchangeAnswer`
- **THEN** `cea.hpp` не объявляет `CapabilitiesExchangeError`; общий `ErrorAnswer` объявлен в `ietf/any/errorAnswer.hpp`

#### Scenario: All Answer bindings have a Request partner
- **WHEN** generator validates the grammar before emission
- **THEN** it passes for all 82 Answer bindings, и каждый использует общий `ErrorAnswer`, а не собственный alias

#### Scenario: ErrorAnswer declared in the any namespace
- **WHEN** generator emits outputs for RFC 6733 and the reviewed grammars
- **THEN** `ietf/any/errorAnswer.hpp` declares both `fastdiam::any::ErrorAnswerData` and `fastdiam::any::ErrorAnswer` in one namespace; no `ietf/common/errorAnswerData.hpp` is generated

#### Scenario: E=1 answer route exists
- **WHEN** MessageRegistry включает `fastdiam::any::ErrorAnswer` для E=1 answer с любым app-id и command-code
- **THEN** decode возвращает `fastdiam::any::ErrorAnswer`

#### Scenario: No per-answer Error alias
- **WHEN** generator emits headers for all 82 Answer bindings
- **THEN** ни один Answer header не объявляет отдельный `*Error`-алиас
