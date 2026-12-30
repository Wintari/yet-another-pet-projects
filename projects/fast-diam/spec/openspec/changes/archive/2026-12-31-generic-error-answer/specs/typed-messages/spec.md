## MODIFIED Requirements

### Requirement: Typed message type

`Message<DataT, ApplicationIdT, CommandCodeT, MessageType>` SHALL наследовать `BaseMessage` и `DataT`. `ApplicationIdT` SHALL быть `ApplicationId<Id>` либо `AnyApplicationId`; `CommandCodeT` — `CommandCode<Id>` либо `AnyCommandCode`. `AnyCommandCode` SHALL допускаться только с `AnyApplicationId`. `MessageInfo` SHALL предоставлять `hasFixedApplicationId`, `hasFixedCommandCode`, kind и matches(header), который игнорирует applicationId для `AnyApplicationId` и commandCode для `AnyCommandCode`; `commandCode` SHALL быть доступен только для `CommandCode<Id>`. `MessageType` SHALL различать Request (R=1,E=0), Answer (0,0), Error (0,1). `Message::createWithApplicationIdAndCommandCode` SHALL создавать сообщение с переданными app-id и command-code; для `CommandCode<Id>` SHALL требоваться равенство Id.

#### Scenario: Type parameters define the message key
- **WHEN** объявлен `using UpdateLocationRequest = Message<UpdateLocationRequestData, ApplicationId<16777251>, CommandCode<316>, MessageType::Request>`
- **THEN** `MessageInfo<Ulr>` содержит applicationId=16777251, commandCode=316 и kind=Request

#### Scenario: AnyApplicationId matches any application
- **WHEN** объявлен `Message<ReAuthRequestData, AnyApplicationId, CommandCode<258>, MessageType::Request>` и заголовок имеет commandCode=258, R=1
- **THEN** `MessageInfo` имеет hasFixedApplicationId=false и matches принимает любой applicationId заголовка

#### Scenario: AnyCommandCode matches any command
- **WHEN** объявлен `Message<ErrorAnswerData, AnyApplicationId, AnyCommandCode, MessageType::Error, true>` и заголовок имеет E=1 с произвольными app-id и command-code
- **THEN** hasFixedCommandCode=false, matches принимает заголовок, а `createWithApplicationIdAndCommandCode` создаёт для него сообщение

#### Scenario: Fixed application cannot use any-command
- **WHEN** Message объявляет any-command-code вместе с фиксированным ApplicationId
- **THEN** генерация/инстанцирование отклоняется static_assert

### Requirement: as<TypedMessage> checks full key

Successful decode SHALL return `BaseMessage`, inheriting `DiamHeader` and `RefCounted<BaseMessage>`. `as<TypedMessage>()` SHALL использовать `MessageInfo<TypedMessage>::matches`, которое сравнивает фиксированные измерения полного ключа `(applicationId, commandCode, R, E)` и игнорирует wildcard-измерения; при несовпадении возвращается nullptr. RTTI is not used.

#### Scenario: Matching message type
- **WHEN** ключ заголовка совпадает с ключом `MessageInfo<TypedMessage>`
- **THEN** as<TypedMessage>() возвращает указатель на TypedMessage

#### Scenario: Wildcard ErrorAnswer matches E=1 answer
- **WHEN** успешно декодирован E=1 answer с произвольными app-id/command-code и типом `fastdiam::any::ErrorAnswer`
- **THEN** `as<fastdiam::any::ErrorAnswer>()` возвращает ненулевой указатель

#### Scenario: Mismatched message type
- **WHEN** ключ заголовка не совпадает с ключом `MessageInfo<TypedMessage>`
- **THEN** as<TypedMessage>() возвращает nullptr

### Requirement: Compile-time message routing registry

`MessageRegistry<MessageTs...>` SHALL строить compile-time staticHash exact-маршрутов по ключу `(applicationId << 32) | (commandCode << 2) | kind`, any-application-маршрутов по `(commandCode, kind)` и any-app+any-command-маршрутов по `(kind)`. `decode<Registry>` SHALL искать в порядке exact → any-app → any-app+any-command, используя одно чтение заголовка и одну арену; при отсутствии всех трёх SHALL возвращаться `UnknownMessageTypeError`. Отдельный fixed-app+any-command маршрут SHALL NOT существовать. Регистрация и глобальный список SHALL отсутствовать: типы поставляет пользователь.

#### Scenario: Registered message is routed
- **WHEN** a wire message matches one `MessageInfo<MessageT>` in the active registry
- **THEN** `decode<Registry>` returns a `BaseMessagePtr` whose `as<MessageT>()` is non-null

#### Scenario: Unknown message key
- **WHEN** the header key is not in the registry
- **THEN** `decode<Registry>` returns `UnknownMessageTypeError`

#### Scenario: Any application route is a fallback
- **WHEN** exact-ключа нет, но commandCode/R/E совпадают с any-маршрутом
- **THEN** `decode<Registry>` возвращает этот message с applicationId из заголовка

#### Scenario: Any application and any command is the last fallback
- **WHEN** exact- и any-app-маршрута нет, но зарегистрирован `fastdiam::any::ErrorAnswer` и у заголовка E=1
- **THEN** `decode<Registry>` возвращает `ErrorAnswer` с app-id из заголовка
