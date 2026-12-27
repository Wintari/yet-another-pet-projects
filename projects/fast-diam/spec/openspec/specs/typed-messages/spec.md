# typed-messages Specification

## Purpose

Описывает типизированную модель сообщения: `BaseMessage` и `Message<DataT, applicationIdValue, commandCodeValue, MessageType>`, владение ареной, поля `Required`/`Optional`/`Repeated`, типы значений, Grouped и Enumerated.

## Requirements

### Requirement: Typed message type

`Message<DataT, applicationIdValue, commandCodeValue, MessageType>` SHALL наследовать `BaseMessage` и `DataT`. `MessageType` SHALL различать `Request` (R=1,E=0), `Answer` (0,0) и `Error` (0,1). `MessageInfo<Message<...>>` SHALL быть частичной специализацией, извлекающей параметры типа.

#### Scenario: Type parameters define the message key
- **WHEN** объявлен `using Ulr = Message<UlrData, 16777251, 316, MessageType::Request>`
- **THEN** `MessageInfo<Ulr>` содержит applicationId=16777251, commandCode=316 и kind=Request

### Requirement: as<TypedMessage> checks full key

Successful decode SHALL return `BaseMessage`, inheriting `DiamHeader` and `RefCounted<BaseMessage>`. `as<TypedMessage>()` SHALL compare full key `(applicationId, commandCode, R, E)` with `MessageInfo<TypedMessage>` and return nullptr on mismatch. RTTI is not used.

#### Scenario: Matching message type
- **WHEN** ключ заголовка совпадает с ключом `MessageInfo<TypedMessage>`
- **THEN** as<TypedMessage>() возвращает указатель на TypedMessage

#### Scenario: Mismatched message type
- **WHEN** ключ заголовка не совпадает с ключом `MessageInfo<TypedMessage>`
- **THEN** as<TypedMessage>() возвращает nullptr

### Requirement: Message factory fills the header

`makeMessage<TypedMessage>(hopByHopId, endToEndId, proxiable, retransmitted)` SHALL создавать сообщение с version=1, applicationId/commandCode/R/E из `MessageInfo`, а P/T-биты и оба ID — из аргументов. Message-Length SHALL NOT храниться в DTO.

#### Scenario: Message factory fills the header
- **WHEN** вызывается `makeMessage<Ulr>(hopByHopId, endToEndId, proxiable, retransmitted)`
- **THEN** version=1, applicationId, commandCode и R/E-биты взяты из `MessageInfo`, P/T-биты и оба ID — из аргументов, а Message-Length не хранится в DTO

### Requirement: Owned message arena

`BaseMessage` SHALL владеть `ArenaPtr` (`Ptr<Arena>`); arena-aware поля SHALL хранить только наблюдающий сырой `Arena*`. `Error` SHALL владеть `ArenaPtr` через свой deleter. Всё декодированное содержимое SHALL храниться в этой арене. Результат decode SHALL оставаться валидным после уничтожения входного буфера. Строки, октеты, Grouped-данные и Repeated-списки используют эту арену; сообщение SHALL быть RefCounted.

#### Scenario: Input buffer released
- **WHEN** буфер, переданный в decode, освобождён или перезаписан
- **THEN** поля сообщения продолжают содержать корректные значения

### Requirement: Required and Optional field wrappers

Сгенерированное тело SHALL состоять из полей `Required<Avp<...>>`, `Optional<Avp<...>>` и `Repeated<Avp<...>, Min, Max>`. `Required` SHALL не добавлять данных к Avp. `Optional` SHALL предоставлять `exists()` и булево признание присутствия, отличая отсутствие поля от присутствующего пустого значения.

#### Scenario: Absent optional field
- **WHEN** optional-поле отсутствовало в wire-сообщении
- **THEN** exists() возвращает false

#### Scenario: Present empty optional field
- **WHEN** optional-поле присутствует и содержит пустую строку
- **THEN** exists() возвращает true, и значение пусто

### Requirement: Avp code and vendor metadata

`Avp<Code, Vendor, ValueT, Flags, Mask>` SHALL хранить code и vendor как compile-time константы и значение типа ValueT. Именованный AVP-тип SHALL получать имя из спецификации; отдельного type tag или RTTI для выбора AVP нет. Значение SHALL быть доступно без обязательного ручного копирования.

#### Scenario: Compiled AVP identity
- **WHEN** тип Avp<Code, Vendor, ValueT, Flags, Mask> инстанцирован
- **THEN** его code и vendor равны параметрам шаблона, а ValueType равен ValueT

### Requirement: Separate diameter value types

`UTF8String`, `DiameterIdentity`, `DiameterURI`, `IPFilterRule`, `OctetString`, `Address`, `Time` и числовые типы SHALL быть самостоятельными типами, а не общими alias-ами. Строковые и октетные Avp SHALL хранить view и наблюдающий Arena*. Address доступен через `family()`/`bytes()`, Time — через `secondsSince1900()`, строки и октеты — через `view()`.

#### Scenario: Distinct semantic types
- **WHEN** объявлены UTF8String и DiameterIdentity
- **THEN** это разные C++-типы, каждый со своим Avp-хранилищем

### Requirement: Leaf value classification by tags

`UTF8String`, `DiameterIdentity`, `DiameterURI`, `IPFilterRule` SHALL наследовать `StringValueTag`, а `OctetString` — `OctetStringValueTag`. Концепты `StringValue` и `OctetStringValue` SHALL проверять это наследование, не читая приватные поля через reflect.

#### Scenario: Tags classify leaf Avp values
- **WHEN** `Avp<Code, Vendor, ValueT, Flags, Mask>` инстанцируется с wire-типом
- **THEN** строковая или октетная специализация выбирается по tag-базе, а не по форме агрегата

### Requirement: Grouped data is a diameter-field struct

Grouped-значение SHALL быть сгенерированным агрегатом `XxxData`, все поля которого являются diameter-полями (`Required`, `Optional` или `Repeated`). Сами `XxxData` SHALL не тегироваться. `Avp<Code, Vendor, XxxData, Flags, Mask>` SHALL хранить указатель на данные в корневой арене и давать `operator->`: не-const operator-> SHALL вернуть существующие данные или создать их в арене (get-or-create); const-версия не создаёт.

#### Scenario: Nested grouped value
- **WHEN** Grouped AVP присутствует в сообщении
- **THEN** его Data-структура размещена в корневой арене и доступна через operator->

#### Scenario: Plain aggregate is not grouped
- **WHEN** struct содержит хотя бы одно поле, не являющееся diameter-полем
- **THEN** она не считается Grouped-значением

### Requirement: Grouped decoding

`decode` SHALL разбирать Grouped AVP value как AVP-последовательность той же `Data`-схемы, рекурсивно применять structural validation и размещать результат в корневой арене.

#### Scenario: Nested grouped value is decoded
- **WHEN** Grouped AVP содержит корректные вложенные AVP
- **THEN** `Avp::operator->` возвращает Data со значениями вложенных полей

#### Scenario: Nested required AVP is missing
- **WHEN** в Grouped value отсутствует обязательный AVP
- **THEN** decode возвращает MissingRequiredAvpError

### Requirement: Required field presence

AVP-декодер SHALL проверять присутствие всех `Required` полей; отсутствие SHALL давать `MissingRequiredAvpError`. Проверка дубликатов, Optional max1 и Repeated min/max SHALL быть отложена в будущую валидацию и сейчас не блокирует decode.

#### Scenario: Required AVP is missing
- **WHEN** в Data отсутствует Required поле
- **THEN** decode возвращает MissingRequiredAvpError

#### Scenario: Duplicate optional is accepted for now
- **WHEN** Optional поле встречается дважды
- **THEN** decode не отвергает сообщение из-за дубликата; проверка отложена

#### Scenario: Repeated count below minimum is accepted for now
- **WHEN** Repeated поле встречается меньше minCount раз
- **THEN** decode не отвергает сообщение из-за кратности; проверка отложена

### Requirement: Unknown AVPs

Неизвестный AVP с установленным M-битом SHALL давать UnknownMandatoryAvpError. Неизвестный AVP без M-бита SHALL пропускаться.

#### Scenario: Unknown mandatory AVP
- **WHEN** неизвестный AVP установил M-бит
- **THEN** decode возвращает UnknownMandatoryAvpError

#### Scenario: Unknown optional AVP
- **WHEN** неизвестный AVP не установил M-бит
- **THEN** decoder пропускает его и разбирает остальные поля

### Requirement: Arena binding for constructed fields

При создании `Message` или нового Grouped `Data` SHALL вызываться reflection-bind: все arena-aware поля (строковые, октетные, Grouped `Avp`, `Repeated`) получают указатель на корневую арену. Вложенный Grouped `Data`, созданный `operator->`, SHALL биндиться тем же helper. Binding и arena storage не входят в публичный API Avp.

#### Scenario: Constructed message has bound arena
- **WHEN** сообщение создано `makeMessage<Ulr>(...)` без декодирования
- **THEN** его `Repeated`-могут добавлять элементы через `emplaceBack()` без аргумента, а Grouped `operator->` создаёт Data в арене

### Requirement: Enumerated stores underlying numeric

Сгенерированный Enumerated SHALL быть `enum class` с underlying-типом `int32_t` или `uint32_t`. `Avp<Enum>` SHALL хранить значение типа `EnumT` и возвращать его как `EnumT`; в underlying-целое значение преобразуется только на wire-границе (encode/decode). Неизвестные числовые значения SHALL сохраняться; их проверка отложена.

#### Scenario: Unknown enum number survives
- **WHEN** в wire пришло числовое значение, отсутствующее среди именованных значений enum
- **THEN** значение сохраняется и возвращается как `EnumT`, а не как primitive int.

#### Scenario: Enum access preserves the enum type
- **WHEN** значение `Avp<EnumT>` или не-Grouped `Optional` читается через `get()`, `operator*` или `operator->`
- **THEN** тип результата — `EnumT` (с const/ссылкой по контексту), не его underlying integer.

### Requirement: Repeated intrusive-list storage

`Repeated<AvpT, Min, Max>` SHALL хранить элементы в `yautils::intrusive::List` узлов в арене; узел SHALL содержать `AvpT` и intrusive-ссылку. Публичный API SHALL включать `size()`, `empty()`, `front()`, `begin()`/`end()` и `emplaceBack()` без аренды; внутренние поля списка SHALL быть приватными. `Repeated` SHALL хранить наблюдающий `Arena*`; `emplaceBack()` возвращает nullptr при null arena. Отдельные alias-ы RepeatedOpt/RepeatedReq не вводятся.

#### Scenario: Repeated field value
- **WHEN** поле Repeated успешно декодировано
- **THEN** size() равен числу элементов, а итерация begin()/end() даёт элементы в порядке wire

#### Scenario: Outbound repeated elements are appended
- **WHEN** элемент добавляется через emplaceBack()
- **THEN** узел размещён в корневой арене, а size() и итерация включают новый элемент

### Requirement: AVP and grouped naming

Тип AVP SHALL получать имя из спецификации (`SupportedFeatures`); структура payload Grouped SHALL добавлять суффикс `Data` (`SupportedFeaturesData`). Суффикс `Avp` SHALL добавляться только при реальном конфликте имён. Для primitive AVP отдельный Data-тип SHALL не создаваться.

#### Scenario: Grouped and primitive names
- **WHEN** в спецификации есть Grouped AVP SupportedFeatures и primitive AVP SessionId
- **THEN** генерируются SupportedFeatures и SupportedFeaturesData, а для SessionId Data-тип не создаётся

### Requirement: Compile-time message routing registry

`MessageRegistry<MessageTs...>` SHALL build a compile-time `staticHash` table keyed by `(applicationId << 32) | (commandCode << 2) | kind` from `MessageInfo<MessageT>`, and route `decode<Registry>(span)` to the typed decode using one header parse and one arena. Unknown keys SHALL return `UnknownMessageTypeError`. No runtime registration or global message list SHALL be used: the generated header supplies the type pack (`MessageRegistry<Ulr, Ula, ...>`).

#### Scenario: Registered message is routed
- **WHEN** a wire message matches one `MessageInfo<MessageT>` in the active registry
- **THEN** `decode<Registry>` returns a `BaseMessagePtr` whose `as<MessageT>()` is non-null

#### Scenario: Unknown message key
- **WHEN** the header key is not in the registry
- **THEN** `decode<Registry>` returns `UnknownMessageTypeError`

### Requirement: AVP flag metadata in the field type

`Avp<Code, Vendor, ValueT, Flags, Mask>` SHALL take two explicit `AvpFlag` template arguments: the expected flags from the Must column and the validation mask from Must plus Must not. `operator|` SHALL allow `AvpFlag::Mandatory | AvpFlag::Protected`. V is derived from vendor. `AvpSchema<DataT>::fields[index]` SHALL read both `AvpType::flags` and `AvpType::flagsMask`; no generated per-Data flag table SHALL exist. May and Should-not bits SHALL not be in the mask.

#### Scenario: Explicit flag combination
- **WHEN** a generated AVP type is declared with `AvpFlag::Mandatory | AvpFlag::Protected` for both parameters
- **THEN** its schema metadata carries both M and P bits and the mask includes them

#### Scenario: Known AVP flag validation
- **WHEN** a decoded known AVP header clears a Must M bit or sets a Must-not bit
- **THEN** decode returns `InvalidAvpFlagsError`

#### Scenario: Encoded flags come from the field type
- **WHEN** that field is encoded
- **THEN** the AVP header has both M and P bits set, while V follows from the vendor value

### Requirement: Const Optional access returns ValueType

`Optional<AvpT>` SHALL allow `operator*` and `operator->` on a const object when `ValueType` is not grouped. Dereference SHALL yield `ValueType` (for enumerated AVPs — the enum type, not its underlying integer) with const qualification; `operator->` SHALL return a pointer to the const value.

#### Scenario: Const leaf optional dereference
- **WHEN** a const `Optional<Avp<..., UTF8String, ...>>` is dereferenced
- **THEN** `operator*` returns `const UTF8String&` and `operator->` returns `const UTF8String*`.

#### Scenario: Const enum optional dereference
- **WHEN** a const `Optional<Avp<..., EnumT, ...>>` is dereferenced
- **THEN** `operator*` returns `const EnumT&` and `operator->` returns `const EnumT*`.

### Requirement: Required grouped fields are materialized after arena binding

После привязки арены к созданному `Message` или новому Grouped `Data` каждое поле `Required<Avp<..., GroupedValue, ...>>` SHALL иметь созданные данные в этой арене; материализация SHALL быть рекурсивной для вложенных Required-grouped. Не-const `operator->`, лениво создающий новое Grouped `Data`, SHALL применять то же правило, чтобы результат был готов к encode. До привязки арены данные не создаются.

#### Scenario: Fresh message encodes required grouped data without manual access
- **WHEN** `makeMessage<T>()` returns a message with a Required grouped field and `encodedSize`/`encode` are called without touching that field
- **THEN** encoding succeeds and decode returns the required grouped data.

#### Scenario: Nested required grouped fields are materialized recursively
- **WHEN** a Required grouped Data contains another Required grouped field
- **THEN** both grouped values are materialized after arena binding and survive an encode/decode round-trip.

#### Scenario: Lazy optional grouped creation materializes nested required groups
- **WHEN** a non-const `operator->` lazily creates an Optional grouped Data
- **THEN** its nested Required grouped fields are materialized too and are ready for encode.

### Requirement: Command code is limited to 24 bits

Тип `Message<DataT, applicationIdValue, commandCodeValue, kindValue>` SHALL быть ill-formed, если `commandCodeValue > 0xFFFFFFU`: command code в Diameter header 24-битный.

#### Scenario: Wide command code is rejected
- **WHEN** `Message` is instantiated with a command code greater than `0xFFFFFFU`
- **THEN** the translation is ill-formed with a diagnostic naming the command-code limit.
