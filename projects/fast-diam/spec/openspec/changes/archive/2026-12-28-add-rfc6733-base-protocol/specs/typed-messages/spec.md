## MODIFIED Requirements

### Requirement: Typed message type

`Message<DataT, ApplicationIdT, commandCodeValue, MessageType>` SHALL наследовать `BaseMessage` и `DataT`. `ApplicationIdT` SHALL быть либо `ApplicationId<Id>` с фиксированным 32-битным id, либо `AnyApplicationId`. `MessageInfo` SHALL предоставлять `hasFixedApplicationId`, commandCode, kind и matches(header). `MessageType` SHALL различать Request (R=1,E=0), Answer (0,0), Error (0,1). Для AnyApplicationId matches SHALL игнорировать applicationId заголовка.

#### Scenario: Type parameters define the message key
- **WHEN** объявлен `using Ulr = Message<UlrData, ApplicationId<16777251>, 316, MessageType::Request>`
- **THEN** `MessageInfo<Ulr>` содержит applicationId=16777251, commandCode=316 и kind=Request

#### Scenario: AnyApplicationId matches any application
- **WHEN** объявлен `Message<RarData, AnyApplicationId, 258, MessageType::Request>` и заголовок имеет commandCode=258, R=1
- **THEN** `MessageInfo` имеет hasFixedApplicationId=false и matches принимает любой applicationId заголовка

### Requirement: Compile-time message routing registry

`MessageRegistry<MessageTs...>` SHALL строить compile-time staticHash exact-маршрутов по ключу `(applicationId << 32) | (commandCode << 2) | kind` и any-маршрутов по `(commandCode, kind)`. `decode<Registry>` SHALL сначала искать exact, затем any, используя одно чтение заголовка и одну арену; при отсутствии обоих SHALL возвращаться `UnknownMessageTypeError`. Регистрация и глобальный список SHALL отсутствовать: типы поставляет пользователь.

#### Scenario: Registered message is routed
- **WHEN** a wire message matches one `MessageInfo<MessageT>` in the active registry
- **THEN** `decode<Registry>` returns a `BaseMessagePtr` whose `as<MessageT>()` is non-null

#### Scenario: Unknown message key
- **WHEN** the header key is not in the registry
- **THEN** `decode<Registry>` returns `UnknownMessageTypeError`

#### Scenario: Any application route is a fallback
- **WHEN** exact-ключа нет, но commandCode/R/E совпадают с any-маршрутом
- **THEN** `decode<Registry>` возвращает этот message с applicationId из заголовка

### Requirement: Unknown AVPs

Для strict-схемы без wildcard-поля неизвестный AVP с установленным M-битом SHALL давать `UnknownMandatoryAvpError`, а без M-бита SHALL пропускаться. Если схема оканчивается полем `Repeated<RawAvp>`, неизвестный AVP любого флага SHALL сохраняться в это поле с code, vendor, flags и value.

#### Scenario: Unknown mandatory AVP
- **WHEN** неизвестный AVP установил M-бит
- **THEN** decode возвращает UnknownMandatoryAvpError

#### Scenario: Unknown optional AVP
- **WHEN** неизвестный AVP не установил M-бит
- **THEN** decoder пропускает его и разбирает остальные поля

#### Scenario: Wildcard schema captures an unknown AVP
- **WHEN** сообщение с wildcard-полем получает неизвестный AVP с M-битом
- **THEN** AVP сохраняется в его поле Repeated<RawAvp> без ошибки

### Requirement: Message factories fill the header

`Message::create(hopByHopId, endToEndId, proxiable = false, retransmitted = false, ArenaPtr arena = {})` SHALL создавать fixed-сообщение с applicationId/commandCode/R/E из `MessageInfo`. `Message::createWithApplicationId(applicationId, hopByHopId, endToEndId, ...)` SHALL использоваться для any-сообщений и брать applicationId из аргумента. Арена SHALL быть последним необязательным аргументом; при пустом ArenaPtr фабрика создаёт её сама. Message-Length SHALL NOT храниться в DTO.

#### Scenario: Message factory fills the header
- **WHEN** вызывается `Ulr::create(hopByHopId, endToEndId, proxiable, retransmitted)`
- **THEN** version=1, applicationId, commandCode и R/E-биты взяты из MessageInfo, P/T-биты и оба ID — из аргументов, а Message-Length не хранится в DTO

#### Scenario: Any-application factory fills the supplied id
- **WHEN** вызывается `Rar::createWithApplicationId(16777251, hopByHopId, endToEndId)`
- **THEN** header.applicationId равен 16777251

### Requirement: Command code is limited to 24 bits

Тип `Message<DataT, ApplicationIdT, commandCodeValue, kindValue>` SHALL быть ill-formed, если `commandCodeValue > 0xFFFFFFU`: command code в Diameter header 24-битный.

#### Scenario: Wide command code is rejected
- **WHEN** `Message` is instantiated with a command code greater than `0xFFFFFFU`
- **THEN** the translation is ill-formed with a diagnostic naming the command-code limit.

## ADDED Requirements

### Requirement: Wildcard AVP typed representation

Сообщение или Grouped-структура с последним CCF-полем `*[AVP]` или `1*{AVP}` SHALL иметь поле `Repeated<RawAvp>`: `extraAvps` в message и `avps` в Failed-AVP. `RawAvp` SHALL хранить code, vendor, flags и value; encode SHALL воспроизводить эти данные.

#### Scenario: Failed-AVP contains an arbitrary AVP
- **WHEN** `FailedAvpData` содержит один RawAvp
- **THEN** encode/decode сохраняет code, vendor, flags и value

#### Scenario: Wildcard field is absent from strict message
- **WHEN** message-схема не содержит wildcard-поля
- **THEN** неизвестный AVP не попадает ни в какое поле и обрабатывается по strict-правилу
