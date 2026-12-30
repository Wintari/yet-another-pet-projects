## MODIFIED Requirements

### Requirement: Typed message type

`Message<DataT, ApplicationIdT, CommandCodeT, MessageType>` SHALL наследовать `BaseMessage` и `DataT`. `DataT` SHALL удовлетворять concept `GroupedValue`; `ApplicationIdT` SHALL удовлетворять `ApplicationIdType` и быть `ApplicationId<Id>` либо `AnyApplicationId`; `CommandCodeT` SHALL удовлетворять `CommandCodeType` и быть `CommandCode<Id>` либо `AnyCommandCode`. `AnyCommandCode` SHALL допускаться только с `AnyApplicationId` — через constraint шаблона `Message`. `MessageInfo` SHALL предоставлять `hasFixedApplicationId`, `hasFixedCommandCode`, `commandCode`, kind и matches(header), который игнорирует applicationId для `AnyApplicationId` и commandCode для `AnyCommandCode`. `MessageType` SHALL различать Request (R=1,E=0), Answer (0,0), Error (0,1). `Message::createWithApplicationIdAndCommandCode` SHALL создавать сообщение с переданными app-id и command-code; для `CommandCode<Id>` SHALL требоваться равенство Id.

#### Scenario: Type parameters define the message key
- **WHEN** объявлен `using UpdateLocationRequest = Message<UpdateLocationRequestData, ApplicationId<16777251>, CommandCode<316>, MessageType::Request>`
- **THEN** `MessageInfo<Ulr>` содержит applicationId=16777251, commandCode=316 и kind=Request

#### Scenario: AnyApplicationId matches any application
- **WHEN** объявлен `Message<ReAuthRequestData, AnyApplicationId, CommandCode<258>, MessageType::Request>` и заголовок имеет commandCode=258, R=1
- **THEN** `MessageInfo` имеет hasFixedApplicationId=false и matches принимает любой applicationId заголовка

#### Scenario: AnyCommandCode matches any command
- **WHEN** объявлен `Message<ErrorAnswerData, AnyApplicationId, AnyCommandCode, MessageType::Error, ProxiablePolicy::Allowed>` и заголовок имеет E=1 с произвольными app-id и command-code
- **THEN** hasFixedCommandCode=false, matches принимает заголовок, а `createWithApplicationIdAndCommandCode` создаёт для него сообщение

#### Scenario: Fixed application cannot use any-command
- **WHEN** Message объявляет any-command-code вместе с фиксированным ApplicationId
- **THEN** constraint шаблона Message не выполняется, и инстанцирование отклоняется
