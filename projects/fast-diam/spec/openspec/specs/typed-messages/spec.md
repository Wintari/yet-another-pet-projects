# typed-messages Specification

## Purpose

Описывает типизированную модель сообщения: `BaseMessage` и `Message<DataT, ApplicationIdT, CommandCodeT, MessageType>`, владение ареной, поля `Required`/`Optional`/`Repeated`, типы значений, Grouped и Enumerated.

## Requirements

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

`UTF8String`, `DiameterIdentity`, `DiameterURI`, `IPFilterRule`, `OctetString`, `Address`, `Time` и числовые типы SHALL быть самостоятельными типами, а не общими alias-ами. Строковые и октетные Avp SHALL хранить view и наблюдающий Arena*. Address доступен через `getFamily()`/`getBytes()`, Time — через `getSecondsSince1900()`, строки и октеты — через `view()`.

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

### Requirement: Unknown AVPs

Для strict-схемы без wildcard-поля неизвестный AVP с установленным M-битом SHALL давать `UnknownMandatoryAvpError`, а без M-бита SHALL пропускаться. Если схема оканчивается явным полем `Repeated<RawAvp>`, неизвестный AVP с M-битом SHALL давать `UnknownMandatoryAvpError` (проверка выполняется до wildcard), а без M-бита SHALL сохраняться в это поле с code, vendor, flags и value.

#### Scenario: Unknown mandatory AVP
- **WHEN** неизвестный AVP установил M-бит
- **THEN** decode возвращает UnknownMandatoryAvpError

#### Scenario: Unknown optional AVP
- **WHEN** неизвестный AVP не установил M-бит
- **THEN** decoder пропускает его и разбирает остальные поля

#### Scenario: Wildcard schema captures an unknown optional AVP
- **WHEN** сообщение с явным wildcard-полем получает неизвестный AVP без M-бита
- **THEN** AVP сохраняется в его поле Repeated<RawAvp> без ошибки

#### Scenario: Wildcard schema rejects an unknown mandatory AVP
- **WHEN** сообщение с явным wildcard-полем получает неизвестный AVP с M-битом
- **THEN** decode возвращает UnknownMandatoryAvpError, не сохраняя AVP в wildcard

### Requirement: Arena binding for constructed fields

При создании `Message` или нового Grouped `Data` SHALL вызываться reflection-bind: все arena-aware поля (строковые, октетные, Grouped `Avp`, `Repeated`) получают указатель на корневую арену. Вложенный Grouped `Data`, созданный `operator->`, SHALL биндиться тем же helper. Binding и arena storage не входят в публичный API Avp.

#### Scenario: Constructed message has bound arena
- **WHEN** сообщение создано `Ulr::create(...)` без декодирования
- **THEN** его `Repeated`-могут добавлять элементы через `emplaceBack()` без аргумента, а Grouped `operator->` создаёт Data в арене

### Requirement: Enumerated stores underlying numeric

Сгенерированный Enumerated SHALL быть `enum class` с underlying-типом `int32_t` или `uint32_t`. `Avp<Enum>` SHALL хранить значение типа `EnumT` и возвращать его как `EnumT`; в underlying-целое значение преобразуется только на wire-границе (encode/decode). Неизвестные числовые значения SHALL сохраняться; их проверка отложена.

#### Scenario: Unknown enum number survives
- **WHEN** в wire пришло числовое значение, отсутствующее среди именованных значений enum
- **THEN** значение сохраняется и возвращается как `EnumT`, а не как primitive int.

#### Scenario: Enum access preserves the enum type
- **WHEN** значение `Avp<EnumT>` читается через `get()`, `operator*` или `operator->`, а не-Grouped `Optional` — через `value()`, `operator*` или `operator->`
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

После привязки арены к созданному `Message` или новому Grouped `Data` каждое поле `Required<Avp<..., GroupedValue, ...>>` SHALL иметь созданные данные в этой арене; материализация SHALL быть рекурсивной для вложенных Required-grouped. Не-const `operator->`, лениво создающий новое Grouped `Data`, SHALL применять то же правило, чтобы результат был готов к encode. До привязки арены данные не создаются. Если аллокация арены для этой материализации не удалась, действует требование «Required grouped materialization failure is reported».

#### Scenario: Fresh message encodes required grouped data without manual access
- **WHEN** `Message::create(...)` returns a message with a Required grouped field and `encodedSize`/`encode` are called without touching that field
- **THEN** encoding succeeds and decode returns the required grouped data.

#### Scenario: Nested required grouped fields are materialized recursively
- **WHEN** a Required grouped Data contains another Required grouped field
- **THEN** both grouped values are materialized after arena binding and survive an encode/decode round-trip.

#### Scenario: Lazy optional grouped creation materializes nested required groups
- **WHEN** a non-const `operator->` lazily creates an Optional grouped Data
- **THEN** its nested Required grouped fields are materialized too and are ready for encode.

### Requirement: Command code is limited to 24 bits

Тип `Message<DataT, ApplicationIdT, CommandCodeT, MessageType>` SHALL быть ill-formed, если `CommandCodeT` — `CommandCode<Id>` и `Id > 0xFFFFFFU`: command code в Diameter header 24-битный. `AnyCommandCode` не имеет фиксированного значения. Имя шаблонного параметра сообщения — `messageType`.

#### Scenario: Wide command code is rejected
- **WHEN** `Message` is instantiated with a command code greater than `0xFFFFFFU`
- **THEN** the translation is ill-formed with a diagnostic naming the command-code limit.

### Requirement: Required grouped materialization failure is reported

Если при привязке арены или ленивом создании Grouped Data аллокация для Required-grouped (включая вложенные) не удалась, частично материализованное поле SHALL NOT считаться готовым. Non-const `operator->` SHALL вернуть `nullptr`; `Message::create` SHALL вернуть пустой `MessagePtr`; `decode` SHALL вернуть `OutOfMemoryError`, если эта ошибка встречена раньше другого нарушения.

#### Scenario: Failed factory materialization returns no message
- **WHEN** `Message::create(...)` не смог материализовать Required-grouped поле из-за нехватки памяти арены
- **THEN** он возвращает пустой `MessagePtr`, а не сообщение с `nullptr` в обязательной группе.

#### Scenario: Lazy grouped creation reports allocation failure
- **WHEN** non-const `operator->` не смог выделить или рекурсивно материализовать Required-grouped Data
- **THEN** `operator->` возвращает `nullptr` и не публикует частично созданные данные как готовое поле.

#### Scenario: Decode reports OOM instead of producing a partial message
- **WHEN** разбор сообщения требует повторной материализации Required-grouped поля и арена снова не может её выделить
- **THEN** `decode` возвращает `OutOfMemoryError`, а не успешное сообщение с пустой группой.

### Requirement: Grouped value has explicit no-create and get-or-create paths

`Avp<..., GroupedValue, ...>` SHALL предоставлять `value()` и `valueOrNew()`. `value()` SHALL вернуть текущий указатель или `nullptr` и SHALL NOT создавать Grouped Data. `valueOrNew()` SHALL создать и привязать Data, если указатель пуст. Non-const `operator->` и `operator*` SHALL использовать путь `valueOrNew()`, а const-версии — путь `value()`. Неудачная материализация SHALL оставлять указатель пустым.

#### Scenario: value does not create grouped data
- **WHEN** у свежего `Avp<Grouped>` указатель пуст и вызывается `value()`
- **THEN** `value()` возвращает `nullptr`, данные не создаются и повторный `value()` также возвращает `nullptr`.

#### Scenario: valueOrNew creates grouped data
- **WHEN** у `Avp<Grouped>` с пустым указателем вызывается `valueOrNew()` при доступной арене
- **THEN** возвращается созданный указатель, а последующий `value()` возвращает тот же указатель.

#### Scenario: Non-const grouped operators take the valueOrNew path
- **WHEN** non-const `operator->` или `operator*` используется на `Avp<Grouped>` с пустым указателем
- **THEN** данные создаются, как при `valueOrNew()`; const-версии возвращают только результат `value()` и ничего не создают.

### Requirement: Required field presence and AVP occurrence cardinality

AVP-декодер SHALL проверять присутствие всех `Required` полей; отсутствие SHALL давать `MissingRequiredAvpError`. Для известных `Required` и `Optional` полей второе вхождение SHALL давать `AvpOccursTooManyTimesError` с maximum=1.

#### Scenario: Required AVP is missing
- **WHEN** в Data отсутствует Required поле
- **THEN** decode возвращает MissingRequiredAvpError

#### Scenario: Duplicate optional AVP is rejected
- **WHEN** Optional поле встречается дважды
- **THEN** decode возвращает `AvpOccursTooManyTimesError` с maximum=1 и кодом ошибочного AVP.

#### Scenario: Duplicate required AVP is rejected
- **WHEN** Required поле встречается дважды
- **THEN** decode возвращает `AvpOccursTooManyTimesError` с maximum=1.

### Requirement: Repeated AVP count bounds

Для `Repeated<AvpT, Min, Max>` число вхождений SHALL быть в диапазоне [Min, Max] включительно. Меньше Min SHALL давать `AvpOccursTooFewTimesError` с minimum и actual; больше Max SHALL давать `AvpOccursTooManyTimesError` с maximum. Повторения `Repeated`-поля не являются дубликатом singular AVP.

#### Scenario: Repeated below minimum is rejected
- **WHEN** `Repeated` поле встречается меньше Min раз
- **THEN** decode возвращает `AvpOccursTooFewTimesError` с minimum и actual.

#### Scenario: Repeated above maximum is rejected
- **WHEN** `Repeated` поле встречается больше Max раз
- **THEN** decode возвращает `AvpOccursTooManyTimesError` с maximum.

#### Scenario: Repeated bounds are inclusive
- **WHEN** `Repeated` поле встречается ровно Min или ровно Max раз
- **THEN** decode успешен, все элементы присутствуют в порядке wire.

### Requirement: Optional value access without get

`Optional<AvpT>` SHALL предоставлять `value()` и `valueOrNew()` и SHALL NOT предоставлять `get()`. `value()` SHALL NOT создавать Grouped Data и SHALL NOT менять presence. `valueOrNew()` SHALL выставлять presence при успехе (для Grouped — после создания Data). Non-const `operator->`/`operator*` SHALL использовать `valueOrNew()`, const-версии — `value()`. `set()` SHALL возвращать `bool` и выставлять presence только после успешного присваивания; при `false` presence SHALL NOT меняться. Для inline-значений `value()` возвращает указатель на хранимое значение.

#### Scenario: value read does not mark optional present
- **WHEN** у отсутствующего `Optional` вызывается `value()` (для scalar или Grouped)
- **THEN** указатель возвращается без создания Grouped Data, а `exists()` остаётся false.

#### Scenario: valueOrNew marks optional present
- **WHEN** у отсутствующего `Optional` вызывается `valueOrNew()`
- **THEN** для Grouped создаются данные, `exists()` становится true, и возвращается ненулевой указатель.

#### Scenario: set marks optional present
- **WHEN** у свежего `Optional` вызывается `set()` и присваивание успешно
- **THEN** `set()` возвращает true, а `exists()` становится true.

#### Scenario: failed string set leaves optional absent
- **WHEN** у `Optional<String Avp>` без привязанной арены вызывается `set()`
- **THEN** `set()` возвращает false, `exists()` остаётся false, значение не меняется.

#### Scenario: Optional has no get accessor
- **WHEN** программа пытается обратиться к `get()` у `Optional`
- **THEN** такая перегрузка отсутствует (выражение ill-formed); доступны только `value()`, `valueOrNew()` и операторы.

#### Scenario: Optional operators follow valueOrNew and value
- **WHEN** отсутствующий `Optional` читается через const `operator->` или `operator*`
- **THEN** создание не происходит и presence не меняется; non-const версия использует `valueOrNew()` и выставляет presence.

### Requirement: Message factories fill the header

`Message::create(hopByHopId, endToEndId, proxiable = false, retransmitted = false, ArenaPtr arena = {})` SHALL создавать fixed-сообщение с applicationId/commandCode/R/E из `MessageInfo`. `Message::createWithApplicationId(applicationId, hopByHopId, endToEndId, ...)` SHALL использоваться для any-сообщений и брать applicationId из аргумента. Арена SHALL быть последним необязательным аргументом; при пустом ArenaPtr фабрика создаёт её сама. Message-Length SHALL NOT храниться в DTO.

#### Scenario: Message factory fills the header
- **WHEN** вызывается `Ulr::create(hopByHopId, endToEndId, proxiable, retransmitted)`
- **THEN** version=1, applicationId, commandCode и R/E-биты взяты из MessageInfo, P/T-биты и оба ID — из аргументов, а Message-Length не хранится в DTO

#### Scenario: Any-application factory fills the supplied id
- **WHEN** вызывается `Rar::createWithApplicationId(16777251, hopByHopId, endToEndId)`
- **THEN** header.applicationId равен 16777251

### Requirement: Message is created only through static factories

`Message<DataT, ...>` SHALL не иметь публичного конструктора и свободная `makeMessage` SHALL отсутствовать. Публичное создание SHALL идти только через перегрузки `Message::create(...)`; арена SHALL быть последним необязательным `ArenaPtr`-аргументом со значением `{}` по умолчанию. `Message::create(header, arena = {})` SHALL проверить `MessageInfo<Message>::matches(header)`, затем при пустой арене создать новую `Arena::create()` или использовать переданную, создать Message в арене и проверить материализацию required-групп. При несовпадении header или отказе аллокации SHALL вернуть пустой `MessagePtr`. Конструктор `BaseMessage` SHALL оставаться protected.

#### Scenario: Direct Message construction is unavailable
- **WHEN** проверяется `std::is_constructible_v<Message<...>, const DiamHeader&, const ArenaPtr&>`
- **THEN** результат false; создание возможно только через фабричные методы.

#### Scenario: Factory rejects mismatched header
- **WHEN** `Message::create(header, arena)` получает header с другим ключом
- **THEN** он возвращает пустой `MessagePtr` и не создаёт Message.

#### Scenario: Factory supplies a default or uses an explicit arena
- **WHEN** `Message::create(header)` вызывается без арены, с пустой `ArenaPtr` или с переданной ареной
- **THEN** при совпадающем header первыми двумя вызовами фабрика создаёт арену сама, а в третьем использует переданную; возвращается непустой `MessagePtr` и required-группы готовы к encode.

#### Scenario: Factory constructs valid message and materializes required groups
- **WHEN** header совпадает с `MessageInfo<Message>` и арена доступна
- **THEN** `Message::create` возвращает непустой `MessagePtr`, а required-группы готовы к encode.

### Requirement: String and octet values copy into the arena

`Avp` для `StringValue`/`OctetStringValue` SHALL при `set()` копировать байты в привязанную арену; `get().view()` SHALL указывать на эту копию. `set()` SHALL возвращать `bool`: true при успехе, false при отсутствии арены или нехватке памяти, не меняя прежнее значение. Пустое присваивание SHALL успешно делать view пустым без аллокации. Decode SHALL давать view на копию в арене, а не на входной буфер.

#### Scenario: Set copies from a mutable source
- **WHEN** у привязанного `Avp<StringValue>` вызывается `set()` со view на изменяемый буфер, после чего буфер перезаписывается
- **THEN** `get().view()` всё ещё содержит исходные байты — view указывает на копию в арене.

#### Scenario: Set without arena or memory fails safely
- **WHEN** у строкового/октетного `Avp` нет арены или арена не может выделить память
- **THEN** `set()` возвращает false, а прежнее значение остаётся без изменений.

#### Scenario: Decoded bytes survive input buffer overwrite
- **WHEN** после `decode` входной wire-буфер перезаписывается
- **THEN** строковые и октетные view указывают на копии в арене и сохраняют исходные значения.

### Requirement: Avp implicit value conversion

Не-grouped `Avp<...>` SHALL неявно приводиться к своему `ValueType`: `operator ValueType&() noexcept` и `operator const ValueType&() const noexcept`. Grouped `Avp` не SHALL получать неявную конверсию к `ValueType`.

#### Scenario: Scalar Avp reads as its value
- **WHEN** `uint32_t value = avp;` для не-grouped `Avp<Unsigned32>`
- **THEN** value равен значению avp без вызова get()

#### Scenario: String Avp reads as its value
- **WHEN** `UTF8String value = avp;` для `Avp<UTF8String>`
- **THEN** value является копией текущего UTF8String-значения.

### Requirement: Avp implicit value assignment

Не-grouped `Avp<...>` SHALL поддерживать `operator=(const ValueType&) noexcept`, эквивалентный `set(value)`, и возвращать `Avp&`. `Avp<StringValue>` SHALL также принимать `operator=(std::string_view)`. `Required<AvpT>` SHALL пробрасывать этот assignment. `Optional<AvpT>::operator=` SHALL выставлять `exists()=true` только при успешном set; при ошибке значение и presence остаются прежними. `set()` SHALL остаться bool-возвращающим.

#### Scenario: Scalar assignment through Avp
- **WHEN** `avp = 42u; uint32_t value = avp;`
- **THEN** get() равен 42, а assignment доступен и через Required.

#### Scenario: String assignment copies into the arena
- **WHEN** у привязанного string Avp выполняется `avp = std::string_view{"hello"};`
- **THEN** `get().view()` равен hello и указывает на bytes в арене.

#### Scenario: Optional assignment exposes presence
- **WHEN** отсутствующий Optional получает `optional = value;`
- **THEN** exists() становится true, а значение равно value.

#### Scenario: Failed string assignment preserves previous state
- **WHEN** у string Avp без арены выполняется assignment
- **THEN** прежнее значение сохраняется; для Optional exists() остаётся false.

### Requirement: Implicit leaf value construction

`UTF8String`, `DiameterIdentity`, `DiameterURI`, `IPFilterRule`, `OctetString` и `Time` SHALL быть copy-initializable из своего `std::string_view`, `std::span<const std::byte>` и `std::uint32_t` соответственно (конструкторы не explicit).

#### Scenario: Copy-initialization from view
- **WHEN** `UTF8String text = std::string_view{"x"};` (и аналогично для OctetString/Time)
- **THEN** создаётся значение с этим view/bytes/seconds.

### Requirement: Raw OctetString payload for wildcard-only AVPs

`Failed-AVP` (279) и `QoS-Parameters` (576) SHALL быть представлены как `OctetString`-значения: `FailedAvpAvp::ValueType` и `QosParametersAvp::ValueType` равны `OctetString`, а `.view()` возвращает `std::span<const std::byte>` их сырого payload. Payload — последовательность original AVP; вложенные AVP не разбираются и границы не валидируются. Grouped Data-структуры для этих двух AVP SHALL NOT генерироваться. Encode/decode SHALL сохранять payload байт-в-байт.

#### Scenario: Failed-AVP raw payload roundtrip
- **WHEN** `UpdateLocationAnswer::failedAvp` содержит 12-байтовый original-AVP и сообщение проходит encode → decode
- **THEN** `failedAvp->view()` возвращает те же 12 байт

#### Scenario: QoS-Parameters raw payload type
- **WHEN** сгенерированы AVP RFC 5777
- **THEN** `QosParametersAvp::ValueType` равен `OctetString`

### Requirement: Explicit RawAvp wildcard field

Data-агрегат MAY оканчиваться явным полем `Repeated<RawAvp>` (`extraAvps` в message, `avps` в group). `RawAvp` SHALL хранить code, vendor, flags и value; encode SHALL воспроизводить эти данные. Wildcard-поля из CCF-маркеров `*[AVP]`/`1*{AVP}` генератор не эмитит (см. grammar-generator).

#### Scenario: Explicit wildcard field is absent from strict message
- **WHEN** message-схема не содержит явного wildcard-поля
- **THEN** неизвестный AVP не попадает ни в какое поле и обрабатывается по strict-правилу

### Requirement: Message bitmask values use BitMask<EnumT>

`BitMask<EnumT>` SHALL быть тривиально копируемым value-типом с одним unsigned underlying-полем. API SHALL включать `get(EnumT)`, `set(EnumT, bool = true)`, `value()` и `set(Underlying)`. Named bits SHALL быть сгенерированным `enum class` с одним битом на enumerator; unknown bits SHALL сохраняться через `value()`/`set(Underlying)`. Codec SHALL кодировать и декодировать `BitMask<EnumT>` как underlying unsigned ширины 32 или 64 без изменения wire-format.

#### Scenario: Named bit roundtrip
- **WHEN** `BitMask<SirFlags>` выставлен bit `S6mS6nIndicator` и encoded/decoded как AVP
- **THEN** decoded value возвращает `get(SirFlags::S6mS6nIndicator) == true` и тот же `value()`

### Requirement: Scalar Avp supports pointer access

Каждая не-Grouped специализация `Avp<Code, Vendor, ValueT, Flags, Mask>` SHALL предоставлять `get()`, `operator*()` и `operator->()` для доступа к `ValueType` (const/non-const). `operator->()` SHALL возвращать `&get()`; `Avp<EnumT>` и AVP с `BitMask<EnumT>` SHALL возвращать сам `EnumT` / `BitMask<EnumT>`, не underlying integer. Grouped и `Optional` SHALL сохранять свою семантику.

#### Scenario: Arrow access through Required
- **WHEN** message field имеет тип `Required<SirFlagsAvp>`
- **THEN** `message.sirFlags->get(SirFlags::S6mS6nIndicator)` и `message.sirFlags->set(SirFlags::S6mS6nIndicator, true)` компилируются и работают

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

### Requirement: Vendor flag validation

Для известного AVP заголовок с V=1 и Vendor-ID 0 SHALL отклоняться с InvalidAvpFlagsError. Письменный V-бит SHALL выводиться encoder-ом из compile-time vendor; соответствующий vendor-specific AVP SHALL кодироваться с V=1. AVP с V=0 может соответствовать только vendor 0.

#### Scenario: Vendor bit without vendor id rejected
- **WHEN** a known vendor-0 AVP has V=1 and Vendor-ID 0
- **THEN** decode returns InvalidAvpFlagsError

#### Scenario: Vendor AVP emitted with V
- **WHEN** a vendor-specific Avp is encoded
- **THEN** V is set and Vendor-ID is written
