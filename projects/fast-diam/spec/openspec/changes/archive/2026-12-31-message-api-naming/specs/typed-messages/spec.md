## MODIFIED Requirements

### Requirement: Command code is limited to 24 bits

Тип `Message<DataT, ApplicationIdT, CommandCodeT, MessageType>` SHALL быть ill-formed, если `CommandCodeT` — `CommandCode<Id>` и `Id > 0xFFFFFFU`: command code в Diameter header 24-битный. `AnyCommandCode` не имеет фиксированного значения. Имя шаблонного параметра сообщения — `messageType`.

#### Scenario: Wide command code is rejected
- **WHEN** `Message` is instantiated with a command code greater than `0xFFFFFFU`
- **THEN** the translation is ill-formed with a diagnostic naming the command-code limit.

### Requirement: Message PXY metadata

`Message` SHALL принимать пятый параметр шаблона `ProxiablePolicy proxiablePolicy` (по умолчанию `ProxiablePolicy::NotAllowed`), доступный как `MessageInfo<MessageT>::proxiableAllowed`. Generated message SHALL передавать `ProxiablePolicy::Allowed` ровно тогда, когда его CCF содержит PXY. Decoding a header with P=1 for a message where proxiableAllowed is false SHALL fail with InvalidHeaderFlagsError; Message::create/factory SHALL refuse proxiable=true in that case. PXY-allowed messages accept both P values.

#### Scenario: PXY allows P bit
- **WHEN** a generated Request has PXY in its CCF and is created with proxiable=true
- **THEN** header P is set and decode succeeds

#### Scenario: P is rejected where CCF has no PXY
- **WHEN** a wire message with P=1 is decoded as a message whose CCF has no PXY
- **THEN** decode returns InvalidHeaderFlagsError

#### Scenario: Factory refuses unsupported proxiable
- **WHEN** Message::create is called with proxiable=true for a message without PXY
- **THEN** it returns an empty MessagePtr
