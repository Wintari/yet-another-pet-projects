# diameter-wire Specification

## Purpose

Описывает wire-контракт Diameter-кодека: одно полное сообщение, 20-байтный заголовок, AVP-фрейминг, типы значений, структурную валидацию, ошибки и encode/decode без исключений.

## Requirements

### Requirement: One complete message per decode

`decode(std::span<const std::byte>)` SHALL принимать ровно одно полное Diameter-сообщение: 20-байтный заголовок и данные до объявленного `Message-Length`. Длина span SHALL быть равна `Message-Length`. Буфер короче 20 байт — нарушение предусловия/framing, не `ErrorPtr`; framing и reassembly снаружи.

#### Scenario: Exact message length
- **WHEN** передан буфер, начинающийся с заголовка, и его длина равна Message-Length
- **THEN** decode разбирает это одно сообщение

#### Scenario: Declared length differs from span
- **WHEN** Message-Length не равен размеру переданного span
- **THEN** decode возвращает Ptr<Error> и не читает AVP

#### Scenario: Buffer shorter than a header
- **WHEN** передан буфер короче 20 байт
- **THEN** это нарушение предусловия вызывающего; Diameter-ошибка не создаётся

### Requirement: Diameter header fields

Первые 20 байт SHALL разбираться как Diameter header: version, Message-Length, commandFlags, 24-битный commandCode, applicationId, hopByHopId, endToEndId. Разбор SHALL принимать только Version 1. `DiamHeader` SHALL хранить version, commandFlags, commandCode, applicationId, hopByHopId и endToEndId; поля SHALL заполняться один раз и далее быть неизменяемыми.

#### Scenario: Header round-trip
- **WHEN** передан заголовок с Version 1 и заданными полями
- **THEN** поля DiamHeader равны переданным значениям, кроме Message-Length

#### Scenario: Unsupported version
- **WHEN** Version не равен 1
- **THEN** decode возвращает Ptr<Error> до чтения AVP

### Requirement: Message-Length is wire-only

Message-Length SHALL использоваться только локально для проверки размера сообщения и SHALL NOT храниться в `DiamHeader`.

#### Scenario: Message-Length is not a DTO field
- **WHEN** передан корректный заголовок с Message-Length
- **THEN** Message-Length использован для валидации и отсутствует в DiamHeader

### Requirement: General command flags

`commandFlags` SHALL обозначать общие Command Flags заголовка Diameter: R, P, E, T и reserved-биты. `ULR-Flags` SHALL быть отдельным AVP тела, не частью `commandFlags`.

#### Scenario: Command-specific flags are AVPs
- **WHEN** разбирается ULR с AVP ULR-Flags
- **THEN** ULR-Flags находится в UpdateLocationRequestData как AVP, а commandFlags содержит только флаги заголовка

### Requirement: Schema chosen by full header key

`decode<Registry>` SHALL выбирать схему тела из одного активного словаря по полному ключу `(applicationId, commandCode, R, E)` через compile-time `MessageRegistry<MessageTs...>`. Если exact-ключ не найден, SHALL проверяться any-маршрут по `(commandCode, R, E)`; exact-маршрут имеет приоритет. Несколько версий или профилей словаря одновременно не поддерживаются. Неизвестный ключ SHALL возвращать UnknownMessageTypeError.

#### Scenario: Request and answer are distinct
- **WHEN** два сообщения имеют одинаковые applicationId и commandCode, но разный R-бит
- **THEN** они выбирают разные схемы тела

#### Scenario: Unknown command key
- **WHEN** полного ключа нет в активном словаре
- **THEN** decode возвращает Ptr<Error>

#### Scenario: Application-agnostic route
- **WHEN** exact-ключ отсутствует, но commandCode/R/E совпадают с any-маршрутом
- **THEN** decode выбирает этот any-маршрут и сохраняет applicationId из заголовка

### Requirement: AVP framing and boundary checks

Каждый AVP SHALL начинаться с 4-байтного AVP Code, 1-байтного Flags и 3-байтного AVP Length; V-бит добавляет 4-байтный Vendor-ID. AVP Length SHALL включать заголовок и данные, но не padding. Decoder SHALL проверять границы и наличие всего 4-байтного padding; нарушение SHALL давать структурный Ptr<Error>.

#### Scenario: AVP without and with vendor
- **WHEN** AVP имеет V=0 или V=1 и корректную длину
- **THEN** поля AVP разобраны с нужным смещением значения

#### Scenario: Truncated AVP
- **WHEN** AVP Length выходит за границу буфера или меньше заголовка
- **THEN** decode возвращает Ptr<Error>

### Requirement: RFC 6733 value types

Кодек SHALL поддерживать типы RFC 6733 §4.2–4.3: OctetString, UTF8String, DiameterIdentity, DiameterURI, IPFilterRule, Unsigned32, Unsigned64, Integer32, Integer64, Float32, Float64, Address, Time, Enumerated и Grouped. Ширины и представление значений SHALL соответствовать RFC 6733; числа хранятся в сетевом порядке.

#### Scenario: Message with RFC value types
- **WHEN** сообщение содержит AVP каждого поддерживаемого типа с корректной длиной
- **THEN** decode возвращает типизированные значения без потери данных

### Requirement: RFC-lenient reserved-bit policy

Decoder SHALL игнорировать reserved-биты Diameter header и AVP flags. Он SHALL отклонять явно запрещённые RFC 6733 комбинации флагов (например, E в запросе, T в ответе, R и E одновременно) как структурную ошибку. Strict-режим и `DecodeOptions` для этого не вводятся; обработка M-бита SHALL соответствовать RFC 6733.

#### Scenario: Reserved bits are tolerantly ignored
- **WHEN** в header или AVP flags установлен reserved-бит
- **THEN** decode продолжает разбор, если остальные данные корректны

#### Scenario: Explicitly forbidden flag combination
- **WHEN** установлена запрещённая RFC комбинация R/E/T
- **THEN** decode возвращает Ptr<Error>

### Requirement: Structural validation scope

`decode` SHALL проверять структуру wire/CCF: границы, длины, version и length, флаги, обязательность, правила unknown M-bit, разрядность типов и кардинальность известных AVP. Дубликат `Required`/`Optional` AVP, превышение `max` или недобор `min` для `Repeated` SHALL давать `AvpOccursTooManyTimesError` или `AvpOccursTooFewTimesError` и останавливать разбор. Семантические TS-инварианты (условные/XOR-правила и валидность значения enum) SHALL быть отложены в будущую валидацию.

#### Scenario: Missing required AVP
- **WHEN** в сообщении нет обязательного для грамматики AVP
- **THEN** decode возвращает структурный Ptr<Error>

#### Scenario: Structurally valid, semantically invalid
- **WHEN** сообщение нарушает только TS-семантику, но не wire/CCF
- **THEN** decode его принимает

### Requirement: First error and Ptr<Error> result

`decode` SHALL возвращать `yautils::Expected<BaseMessagePtr, ErrorPtr>` и останавливаться на первом нарушении. В результате SHALL быть один `ErrorPtr` с внутренним `ErrorKind` и контекстом разбора; он SHALL NOT содержать Diameter Result-Code и SHALL NOT оставлять частичный DTO.

#### Scenario: Success
- **WHEN** сообщение структурно корректно
- **THEN** результат содержит `BaseMessagePtr`

#### Scenario: Failure
- **WHEN** встречено первое нарушение
- **THEN** разбор прекращается и возвращается один Ptr<Error>

### Requirement: Typed error hierarchy

Ошибки SHALL образовывать иерархию: базовый `Error` наследует `DiamHeader` и `RefCounted<Error, ErrorDeleter>`, содержит внутренний `ErrorCode` и `as<ExactError>()`. Конкретные подклассы по виду нарушения несут типизированный контекст. Ошибок без разобранного DiamHeader нет: короткий буфер — предусловие.

#### Scenario: Error exposes parsed header
- **WHEN** decode вернул ошибку после разбора заголовка
- **THEN** Error содержит этот DiamHeader и доступен через as<ExactError>()

#### Scenario: Short input is not an Error
- **WHEN** span короче 20 байт
- **THEN** никакой Error-объект не создаётся

### Requirement: Encode and round-trip

Кодек SHALL предоставлять encode типизированного сообщения в wire-буфер: заголовок с вычисленным Message-Length, AVP с корректными длинами и padding. Для сообщения, успешно декодированного, `decode(encode(message))` SHALL давать эквивалентное типизированное сообщение при том же активном словаре.

#### Scenario: Round-trip of decoded message
- **WHEN** сообщение успешно декодировано и затем закодировано
- **THEN** повторный decode даёт эквивалентный набор значений полей

### Requirement: Encode lengths

`encodedSize(message)` SHALL return the total wire size (20-byte header + padded AVPs). `encode(message, span)` SHALL write the header and present fields, compute Message-Length and AVP Length by backpatching and pad every AVP to 4 bytes. V SHALL be derived from vendor.

#### Scenario: Generated mandatory/protected flags are emitted
- **WHEN** an AVP type has `AvpFlag::Mandatory | AvpFlag::Protected` in its flags and mask arguments
- **THEN** the encoded AVP has both M and P bits set

### Requirement: Known AVP flag validation

`AvpSchema<DataT>::fields[index]` SHALL expose `flags` (Must bits) and `flagsMask` (Must + Must not) from `Avp::flags`/`flagsMask`. The decoder SHALL accept known AVP flags only when `(actual & flagsMask) == (flags & flagsMask)`, else return `InvalidAvpFlagsError`. May and Should-not bits SHALL not be masked.

#### Scenario: Known AVP has the wrong Must flag
- **WHEN** a known AVP has a Must M bit cleared
- **THEN** decode returns `InvalidAvpFlagsError`

#### Scenario: Backpatched message length
- **WHEN** a message with optional and repeated fields is encoded
- **THEN** Message-Length equals the written byte count and every AVP Length excludes its padding

### Requirement: AVP error context preserves the available vendor

Когда `decodeAvpFrameMeta` создаёт `InvalidAvpLengthError` для AVP с установленным Vendor-битом и в буфере доступны минимум 12 байт заголовка, `error->avp().key().vendor()` SHALL равняться Vendor-ID из байтов 8..11, а `code()` SHALL равняться AVP Code. Если 12 байт заголовка недоступны, vendor неизвестен и может быть 0.

#### Scenario: Vendor survives a bad AVP length
- **WHEN** V-bit AVP с Vendor-ID 10415 имеет объявленную AVP Length меньше 12, но 12-байтный заголовок присутствует
- **THEN** `InvalidAvpLengthError::avp().key().vendor() == 10415` и `code()` равен AVP Code.

### Requirement: AvpContext availableBytes has one meaning

`AvpContext::availableBytes()` SHALL означать число байт, доступных для AVP от его начала. Для разобранного AVP SHALL равняться `AvpFrameMeta::length()` (заголовок + payload, без padding). Для `InvalidAvpLengthError` SHALL равняться числу байт, оставшихся в буфере от начала AVP. Поле SHALL NOT означать размер payload `value().size()`.

#### Scenario: Post-frame error carries full AVP length
- **WHEN** AVP с 8-байтным заголовком и 5-байтным payload даёт `InvalidAvpValueError`
- **THEN** `error->avp().availableBytes() == 13`, а не 5.

#### Scenario: Invalid length error keeps remaining buffer size
- **WHEN** `decodeAvpFrameMeta` получает слишком короткий/длинный AVP
- **THEN** `error->avp().availableBytes()` равно числу байт буфера от начала AVP (как раньше).

### Requirement: Error factories own the arena

`ErrorT::create(header, ...контекст..., ArenaPtr arena = {})` SHALL создавать ошибку в переданной арене; при пустой `ArenaPtr` фабрика SHALL создать арену сама. `ErrorDeleter` SHALL хранить `ArenaPtr`, удерживать арену до завершения деструктора и вызывать `~Error()` вместо `delete`. При отказе создать ошибку (нет арены или памяти) фабрика SHALL завершить выполнение через `std::terminate()`.

#### Scenario: Error survives destroyed message
- **WHEN** сообщение-кандидат уничтожено после ошибки разбора
- **THEN** Error остаётся валидным до последнего `ErrorPtr`, а арена освобождается после деструктора

#### Scenario: Error factory accepts an optional arena
- **WHEN** `ErrorT::create(header, ...контекст..., arena)` вызван с ареной или без неё
- **THEN** переданная арена используется, а при отсутствии арены создаётся новая; ошибка остаётся валидной до последнего `ErrorPtr`.

### Requirement: Error creation is factory-only

`Error`-подклассы SHALL иметь приватные конструкторы; свободная `makeDecodeError` SHALL отсутствовать. Публичное создание ошибки SHALL идти через `ErrorT::create(header, ...контекст..., ArenaPtr arena = {})`, возвращающий `ErrorPtr`. Все пути decode SHALL передавать в эту фабрику арену, в которой создаётся сообщение.

#### Scenario: Error subclass constructors are unavailable
- **WHEN** проверяется конструктор конкретного `Error`-подкласса
- **THEN** он не является publicly constructible; доступен только фабричный метод `create`.

#### Scenario: Decode errors use the message arena
- **WHEN** decode создаёт ошибку в переданной арене
- **THEN** ошибка и сообщение разделяют арену, а `Error::as<ExactErrorT>()` возвращает корректный тип.

### Requirement: Public decode result survives hot-path result internalization

Внутренняя замена Expected на ErrorPtr/out-параметр SHALL NOT менять публичный результат decodeAvpFrameMeta и decodeAvpValue: при успехе SHALL возвращаться то же значение, при ошибке — тот же конкретный Error и контекст. Публичные сигнатуры SHALL оставаться Expected-возвращающими.

#### Scenario: Public wrapper success
- **WHEN** decodeAvpValue или decodeAvpFrameMeta получает корректный ввод
- **THEN** Expected содержит то же типизированное значение, что и до изменения.

#### Scenario: Public wrapper error
- **WHEN** внутренний decoder возвращает ErrorPtr
- **THEN** публичная Expected-обёртка возвращает unexpected с тем же Error.

### Requirement: Decode reports the first error detected by its implementation

При наличии нескольких ошибок decode SHALL возвращать только одну — первую ошибку, обнаруженную реализацией. Порядок обнаружения ошибок MAY зависеть от реализации, в том числе между ошибками внутри grouped-поля и ошибками в другом AVP (RFC 6733 §7). После обнаружения ошибки разбор прекращается.

#### Scenario: Error inside an earlier grouped AVP need not win
- **WHEN** grouped AVP с ошибкой встречается в wire раньше другого ошибочного AVP
- **THEN** decode MAY вернуть ошибку любого из этих AVP, если именно её реализация обнаружила первой.

#### Scenario: Exactly one error is returned
- **WHEN** сообщение содержит несколько независимых ошибок
- **THEN** результат содержит один ErrorPtr, а не набор ошибок.
