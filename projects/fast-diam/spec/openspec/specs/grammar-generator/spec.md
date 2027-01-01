# grammar-generator Specification

## Purpose

Описывает вход генератора из официальных грамматик Diameter, проверку словаря и детерминированную генерацию C++-типов. Покрыты RFC 6733, TS 29.272, TS 29.273, TS 29.228/29.229 (Cx/Dx), TS 29.328/29.329 (Sh), TS 29.336 (S6m/S6n/S6t), TS 29.338 (S6c/SGd), TS 29.173 (SLh) и TS 29.109 (Zh/Zn/Zpn), TS 29.234 (Wx/Pr), TS 29.344 (PC4a), TS 29.388 (V4), TS 29.330 (Sc), TS 29.128 (T6a/T6b), TS 29.368 (Tsp), TS 29.337 (T4), TS 29.153 (Ns), TS 29.154 (Nt/Nta), TS 29.343 (PC2), TS 29.389 (V6), TS 29.468 (MB2-C), TS 29.283 (DDM), TS 29.212 (Gx/Gxx/Sd/S15/St), TS 29.214 (Rx), TS 29.215 (S9/S9a), TS 29.217 (Np), TS 29.219 (Sy); TS 29.228 и TS 29.328 — flow/IE-content зависимости без собственных Diameter grammar definitions; остальные TS запланированы.

## Requirements

### Requirement: Spec-derived reviewable grammar input

Генератор SHALL читать только ревьюируемые текстовые файлы: CCF-блоки, каталог AVP и каталог enum-значений, извлечённые из официальных RFC/3GPP, с указанием документа, версии и раздела. Он SHALL NOT читать PDF напрямую и SHALL NOT требовать рукописную TOML-схему. Каждый AVP SHALL иметь code, vendor, имя, wire-тип и AVP Flag rules (`Must`/`May`/`Should not`/`Must not`).

#### Scenario: Missing source reference
- **WHEN** определение AVP, CCF-блок или запись enum-значений не содержит ссылки на документ, версию и раздел
- **THEN** генератор сообщает ошибку грамматики до записи файлов

#### Scenario: Day-Of-Week-Mask is a bitmask
- **WHEN** в каталоге AVP `Day-Of-Week-Mask` имеет wire-тип `Unsigned32` (RFC 5777 §4.2.4)
- **THEN** генератор не создаёт для него enum-тип, а создаёт обычный AVP типа `Unsigned32`

### Requirement: Grammar validation before generation

Генератор SHALL проверять грамматику до записи C++: уникальность AVP по паре (vendor, code) и по имени, существование ссылок, отсутствие циклов Grouped, корректность min/max и ключей сообщений. При нарушении генератор SHALL завершаться ошибкой, не создавая частичный вывод.

#### Scenario: Duplicate AVP code
- **WHEN** два определения имеют одни vendor и code
- **THEN** генератор завершается ошибкой с путём к обоим определениям

#### Scenario: Unknown reference or grouped cycle
- **WHEN** поле ссылается на отсутствующее имя или Grouped-типы замыкаются в цикл
- **THEN** генератор сообщает ошибку до записи файлов

### Requirement: Generated typed model

Генератор SHALL создавать C++20-типы Avp<Code, Vendor, ValueT, Flags, Mask>, Grouped-структуры Xxx и message payload-структуры XxxData с полями Required/Optional/Repeated согласно CCF. Он SHALL также создавать привязку схемы к полному ключу (applicationId, commandCode, R, E). Результат SHALL компилироваться с C++20 и без исключений/RTTI.

#### Scenario: Compiling generated header
- **WHEN** генератор выдал заголовок выбранного среза
- **THEN** он компилируется как C++20 с -fno-exceptions -fno-rtti вместе с fastdiam::codec

### Requirement: AVP, enum, Data and message naming

AVP aliases SHALL иметь суффикс `Avp` и находиться в flat `namespace fastdiam` (`SessionIdAvp`, `SupportedFeaturesAvp`). Enum-типы SHALL называться именем AVP без суффикса (`AuthSessionState`), а Data-структуры Grouped AVP — именем AVP без суффикса (`SupportedFeatures`); для primitive AVP отдельный Data-тип SHALL NOT создаваться. Message alias SHALL называться полным именем команды (`fastdiam::s6a::UpdateLocationRequest`), его payload Data — полным именем с суффиксом `Data` (`fastdiam::s6a::UpdateLocationRequestData`). Message payload Data SHALL определяться в message-заголовке и в том же `namespace fastdiam::<interface>`, что и alias; AVP aggregate SHALL NOT содержать message Data. Короткое имя сообщения (`Ulr`) SHALL использоваться только для имени файла.

#### Scenario: Generated Grouped and primitive names
- **WHEN** спецификация содержит Grouped AVP SupportedFeatures, Enumerated AVP Auth-Session-State и primitive AVP SessionId
- **THEN** сгенерированы `SupportedFeatures` (Data), `SupportedFeaturesAvp` (alias), `AuthSessionState` (enum) и `SessionIdAvp`; отдельных `Data`-типов для primitive AVP нет

### Requirement: Deterministic generated output

При одинаковом входе генератор SHALL выдавать побайтно идентичный C++: без timestamp, случайных имён и зависимости от порядка обхода; элементы SHALL быть стабильно отсортированы. `--check` SHALL перегенерировать во временный каталог и вернуть ненулевой код, если файлы в репозитории отличаются.

#### Scenario: Repeated generation is identical
- **WHEN** генератор запущен дважды на одном входе
- **THEN** полученные файлы совпадают побайтно

#### Scenario: Stale generated code
- **WHEN** сгенерированный C++ в репозитории не совпадает с результатом --check
- **THEN** --check завершается ненулевым кодом

### Requirement: Generated output belongs to fastDiam

Генератор, исходные грамматики и документация SHALL находиться в контейнере проекта рядом с документацией, вне code-репозитория fastDiam. Сгенерированный C++ SHALL коммититься в fastDiam и считаться производным артефактом; ручные правки generated-файлов не допускаются.

#### Scenario: Where generated code lives
- **WHEN** генерация выполнена успешно
- **THEN** исходные данные остаются в контейнере, а C++-результат лежит в fastDiam и участвует в сборке

### Requirement: Generated header layout and namespaces

Генератор SHALL писать AVP-заголовки в usage-layered пути (`fastdiam/dictionary/avps/common.hpp`, `fastdiam/dictionary/avps/<family>/<interface>/common.hpp`, `fastdiam/dictionary/avps/<family>/<interface>/<message>.hpp`), message-заголовки — в `fastdiam/dictionary/messages/<family>/<interface>/<message>.hpp`, где family — `ietf`, `3gpp` или `etsi`; ядро уже лежит в `fastdiam/codec/`. `fastdiam/` в корне репозитория — единственный build include root, без модульных `*/include`. Публичные include-пути — `<fastdiam/dictionary/avps/...>` и `<fastdiam/dictionary/messages/...>`. CMake SHALL иметь BUILD_INTERFACE = корень репозитория, INSTALL_INTERFACE = ${CMAKE_INSTALL_INCLUDEDIR} и install SHALL раскладывать заголовки в `include/fastdiam/`. AVP aliases SHALL иметь суффикс `Avp` и находиться в flat `namespace fastdiam`; enum и Grouped Data SHALL также находиться в `fastdiam` без суффиксов `Enum`/`Data`. Message payload Data и message aliases SHALL находиться в `namespace fastdiam::<interface>` внутри соответствующего message-заголовка.

#### Scenario: RFC 6733 messages and shared AVPs
- **WHEN** генератор обрабатывает source RFC 6733
- **THEN** 14 message-определений дают 16 RFC-файлов: шесть App-ID 0 (CER/CEA, DPR/DPA, DWR/DWA) находятся в `fastdiam/dictionary/messages/ietf/common/` (namespace `fastdiam::common`), восемь AnyApplicationId (ACR/ACA, RAR/RAA, STR/STA, ASR/ASA) — в `fastdiam/dictionary/messages/ietf/any/` (namespace `fastdiam::any`), а ACR/ACA дополнительно имеют aliases в `fastdiam/dictionary/messages/ietf/accounting/` с `ApplicationId<3>` для split accounting. AVP — в layered-заголовках по usage-области (частный случай: `fastdiam/dictionary/avps/common.hpp` для AVP, используемых несколькими interface); типы доступны как `fastdiam::common::CapabilitiesExchangeRequest`, `fastdiam::any::ReAuthRequest`, `fastdiam::accounting::AccountingRequest`, `fastdiam::SessionIdAvp`. Message-заголовок не включает `core/decode.hpp` или `core/encode.hpp`.

#### Scenario: Messages module includes
- **WHEN** code repository is configured after generation
- **THEN** CMake include root — корень репозитория (единственный), generator default `--out` — `fast-diam`, а отдельного `--avps-out` нет.

#### Scenario: Registry is user-composed
- **WHEN** сгенерированные сообщения используются с `decode`
- **THEN** генератор не выпускает registry alias, а пользователь собирает `MessageRegistry<fastdiam::common::CapabilitiesExchangeRequest, fastdiam::common::CapabilitiesExchangeAnswer, ...>` сам.

#### Scenario: Deterministic multi-file check
- **WHEN** запущен `--check` и хотя бы один ожидаемый файл отсутствует, отличается или появился лишний сгенерированный заголовок
- **THEN** `--check` завершается ненулевым кодом с перечнем расхождений.

#### Scenario: Installed headers use the include prefix
- **WHEN** выполнен `cmake --install` во временный prefix
- **THEN** заголовки находятся в `<prefix>/include/fastdiam/codec`, `.../include/fastdiam/dictionary/avps` и `.../include/fastdiam/dictionary/messages`, а не в корне prefix.

### Requirement: AVP flag rule columns are mutually exclusive

Генератор SHALL отклонять любое пересечение колонок правил AVP-флагов (Must, May, Should not, Must not), независимо от числа букв в колонке. Ошибка SHALL быть `GrammarError` до записи сгенерированных файлов; однобуквенные `M`, `P`, `V` не являются исключением.

#### Scenario: Single-letter flag conflict is rejected
- **WHEN** AVP имеет `Must=M` и `Must not=M` (или другую пару колонок с общим однобуквенным флагом)
- **THEN** валидатор грамматики завершается с ошибкой до генерации C++.

#### Scenario: Disjoint flag columns are accepted
- **WHEN** один и тот же флаг не встречается в двух колонках
- **THEN** валидатор грамматики принимает AVP и генерация продолжается.

### Requirement: AVP headers are layered by message usage

Генератор SHALL раскладывать AVP-заголовки по области использования, транзитивно обходя ссылки сообщений через поля Grouped, а не по источнику TS. AVP, достижимый только из одного generated message-заголовка, SHALL находиться в per-message AVP-заголовке `fastdiam/dictionary/avps/<family>/<interface>/<message>.hpp`. AVP, используемый несколькими message-заголовками одного `<family>/<interface>`, SHALL находиться в `fastdiam/dictionary/avps/<family>/<interface>/common.hpp`. AVP, используемый message-заголовками нескольких interface одного семейства, SHALL находиться в domain-common заголовке `fastdiam/dictionary/avps/<family>/common.hpp`. AVP, используемый message-заголовками разных семейств, SHALL находиться в base-заголовке `fastdiam/dictionary/avps/common.hpp`. Source TS SHALL оставаться только provenance, а не компонентом пути.

AVP, недостижимый ни из одного message через Grouped-поля, SHALL не считаться нормальным состоянием: генератор SHALL печатать warning с его именем в stderr и не SHALL завершаться из-за него ошибкой. Такой unused AVP SHALL NOT генерироваться в C++-заголовках.

Для каждого message-заголовка SHALL всегда генерироваться соответствующий per-message AVP-заголовок, даже если локальных AVP нет; тогда он SHALL быть компоновщиком, который включает только app-common. Такой composer SHALL NOT открывать namespace fastdiam и SHALL NOT включать стандартные либо core-заголовки; кроме header guard он содержит только include app-common. Per-message AVP-заголовок SHALL включать app-common, app-common SHALL включать domain-common, а domain-common SHALL включать base-common. Include-зависимости SHALL идти на тот же или более общий уровень; domain-common MAY включать domain-common другого семейства. Генератор SHALL отклонять зависимость на более узкий уровень. Message-заголовок SHALL оставаться тонким: он содержит только message Data/alias, включает `fastdiam/codec/message.hpp` и свой per-message AVP-заголовок. Устаревшие per-source aggregate-заголовки `fastdiam/dictionary/avps/<family>/<ts>.hpp` SHALL NOT генерироваться.

#### Scenario: AVP used only by one message is local

- **WHEN** `SIR-Flags` используется только message-заголовком `fastdiam/dictionary/messages/3gpp/s6m/sir.hpp`
- **THEN** он определён в `fastdiam/dictionary/avps/3gpp/s6m/sir.hpp`, а message-заголовок включает этот per-message AVP-заголовок.

#### Scenario: AVP shared by 3GPP interfaces goes to 3GPP domain common

- **WHEN** `Supported-Features` используется message-заголовками нескольких 3GPP interface
- **THEN** он определён в `fastdiam/dictionary/avps/3gpp/common.hpp`.

#### Scenario: AVP shared across families goes to base common

- **WHEN** `Session-Id` используется message-заголовками из семейств 3gpp и ietf
- **THEN** он определён в `fastdiam/dictionary/avps/common.hpp`, который подключают domain-common заголовки.

#### Scenario: Unused AVP is a generator warning

- **WHEN** AVP не достижим ни из одного message через Grouped-поля
- **THEN** генератор печатает warning с именем этого AVP в stderr, а AVP не попадает в сгенерированные заголовки.

#### Scenario: Message without local AVPs still has a composer

- **WHEN** message не имеет собственных AVP
- **THEN** его per-message AVP-заголовок всё равно существует и содержит include app-common.

#### Scenario: Dependency crosses AVP scope level

- **WHEN** AVP из app-common ссылается Grouped-полем на AVP из per-message заголовка
- **THEN** `validate` отклоняет грамматику как нарушение уровня AVP-заголовков.

### Requirement: Enumerated AVP values are generated from a reviewed catalog

Каждый Enumerated AVP SHALL получать все значения из reviewed enum-каталога `generator/sources/*-enumerations.json`; закрытый пустой `enum class` SHALL NOT генерироваться. Каталог SHALL задавать source, имя, uint32-value и label каждого члена; генератор SHALL проверять полноту AVP, уникальность имён и значений до записи. Для enum с внешним IANA-управляемым пространством значений каталог MAY задавать `open: true` и пустой `members`; в этом случае генерируется пустой `enum class` с фиксированным underlying type.

#### Scenario: Auth-Session-State values
- **WHEN** сгенерирован `AuthSessionState`
- **THEN** он содержит `StateMaintained = 0` и `NoStateMaintained = 1`.

#### Scenario: Missing catalog entry blocks generation
- **WHEN** Enumerated AVP отсутствует в каталоге или каталог содержит лишний/некорректный AVP
- **THEN** генератор сообщает `GrammarError` до записи сгенерированных файлов.

### Requirement: Message bitmask flag catalogs are generated as BitMask<Enum>

Генератор SHALL читать reviewed bitmask-каталоги `generator/sources/*-flags.json` (schema 1, ключ `flags`: AVP name → `{source, bits: [{bit, name, label}]}`). Запись SHALL ссылаться на существующий AVP типа `Unsigned32` или `Unsigned64`; `bit` SHALL быть в диапазоне 0–31/0–63, а имена битов — уникальными валидными C++-идентификаторами. Генератор SHALL отклонять каждый `*-Flags` AVP типа `Unsigned32`/`Unsigned64` без каталога, а также duplicate bit/name или пустой label. Явно пустой каталог (`bits: []`) SHALL быть допустим только тогда, когда релиз не определяет ни одного бита; такой AVP получает пустой scoped enum и `BitMask<>`.

Для каждого такого AVP генератор SHALL выпускать `enum class <PascalName> : std::uint32_t|std::uint64_t` с enumerator'ами `1U << bit`/`1ULL << bit`, а value type соответствующего `Avp` SHALL быть `BitMask<EnumName>` (имя AVP-alias не меняется). AVP-заголовок SHALL включать `<fastdiam/codec/bitMask.hpp>`. `TCP-Flag-Type` (RFC 5777) не имеет именованных битов в RFC и SHALL оставаться `Unsigned32`.

#### Scenario: SIR-Flags gets a typed bitmask enum
- **WHEN** TS 29.336 SIR-Flags имеет catalog entry с bit 0 и именем `S6mS6nIndicator`
- **THEN** AVP-header содержит `enum class SirFlags` с `S6mS6nIndicator = 1U << 0` и `using SirFlagsAvp = Avp<3110, 10415, BitMask<SirFlags>, ...>`

#### Scenario: Missing or invalid flag catalog is rejected
- **WHEN** `*-Flags` AVP отсутствует в каталоге, bit вне ширины или имя/номер повторяются
- **THEN** генератор сообщает GrammarError до записи заголовков

### Requirement: Named numeric enums for Unsigned32 AVPs

Для `Unsigned32` AVP MAY быть задан enum-каталог: тогда генератор SHALL выпускать `enum class <Name> : std::uint32_t` и использовать его как `ValueType` AVP вместо raw `Unsigned32`. Каталог SHALL проходить те же проверки source/members/unique values, что и Enumerated, а AVP alias SHALL иметь имя `<Name>Avp` (имя enum и alias SHALL NOT совпадать). Неизвестные числовые значения SHALL сохраняться. Без enum-каталога `Unsigned32` остаётся raw. Для `Enumerated` каталог по-прежнему обязателен; одновременный enum- и bitmask-каталог для одного AVP SHALL быть ошибкой.

#### Scenario: Named Unsigned32 value generates enum-backed AVP
- **WHEN** для Unsigned32 AVP `Monitoring-Type` задан enum-каталог с members
- **THEN** генерируется `enum class MonitoringType : std::uint32_t` и alias `MonitoringTypeAvp` с ValueType `MonitoringType`

#### Scenario: Unknown numeric value survives
- **WHEN** wire содержит число, отсутствующее в enum-каталоге Unsigned32 AVP
- **THEN** значение сохраняется как значение enum без ошибки

### Requirement: RFC 6733 base protocol coverage

Грамматика SHALL покрывать все 49 AVP RFC 6733, 14 message-типов (семь командных пар) и их enum-значения. Группа Failed-AVP SHALL входить в граф AVP. Числовые Application-ID установлены только там, где RFC 6733 закрепляет их за базовой командой.

#### Scenario: Full RFC 6733 catalog
- **WHEN** разобран reviewed RFC 6733 source
- **THEN** в нём 49 RFC AVP, 14 RFC message-типов и 54 enum-каталога

#### Scenario: Fixed and application-specific base commands
- **WHEN** сгенерированы RFC message-алиасы
- **THEN** CER/CEA, DPR/DPA, DWR/DWA имеют ApplicationId<0>, а RAR/RAA, STR/STA, ASR/ASA, ACR/ACA — AnyApplicationId

### Requirement: Message Application-ID metadata

Message с CCF-заголовком без числового Application-ID SHALL требовать явной строки `Application-Id: <uint32>` либо `Application-Id: any` между Source и ccf-блоком. Генератор SHALL отклонять отсутствие metadata, её конфликт с числовым id и unknown metadata.

#### Scenario: Any metadata resolves missing header id
- **WHEN** CCF имеет < Diameter Header: 258, REQ > и `Application-Id: any`
- **THEN** MessageSpec.application_id равен None и генерируется AnyApplicationId

#### Scenario: Missing metadata is an error
- **WHEN** в CCF нет числового application-id и нет metadata
- **THEN** генератор завершается GrammarError до записи файлов

### Requirement: Wildcard AVP grammar fields are validated but not emitted

Генератор SHALL принимать `*[AVP]` и `1*{AVP}` только как последнее repeated-поле сообщения или группы, но SHALL NOT генерировать для wildcard поле (вроде `extraAvps`) или `RawAvp`-член в сгенерированных Data. Wildcard-поле SHALL исключаться из поиска AVP-зависимостей и проверки циклов. Decoder SHALL отклонять unknown AVP с M-bit как `UnknownMandatoryAvpError`, а unknown AVP без M-bit SHALL игнорировать.

#### Scenario: Message wildcard is not emitted
- **WHEN** CCF содержит `* [ AVP ]` последним
- **THEN** в сгенерированной Data-структуре нет `extraAvps` или поля `RawAvp`

#### Scenario: Group wildcard is not emitted
- **WHEN** Grouped-структура с именованными полями содержит `* [ AVP ]` последним
- **THEN** сгенерированная Data-структура не содержит wildcard-члена `avps`

#### Scenario: Non-trailing wildcard is rejected
- **WHEN** wildcard AVP не последний или не repeated
- **THEN** генератор сообщает GrammarError до записи C++

### Requirement: Wildcard-only AVP payloads are raw OctetString

AVP, у которого CCF-тело группы состоит только из wildcard (`Failed-AVP`, `QoS-Parameters`), SHALL моделироваться как `OctetString`-значение с `view()`-span сырых байт всего payload, а не как Grouped Data-структура. Для него SHALL NOT генерироваться `struct`; `wire_type` в AVP-каталоге и registry SHALL быть `OctetString`; на wire AVP остаётся Grouped TLV, чей payload — последовательность original-AVP, не разбираемая кодеком. `Failed-AVP` SHALL иметь `FailedAvpAvp::ValueType == OctetString`, `QoS-Parameters` — `QosParametersAvp::ValueType == OctetString`.

#### Scenario: Failed-AVP is raw OctetString
- **WHEN** AVP-каталог RFC 6733 содержит `Failed-AVP | 279 | 0 | OctetString`
- **THEN** генерируется `FailedAvpAvp = Avp<279, 0, OctetString, ...>` без `struct FailedAvp`

#### Scenario: QoS-Parameters is raw OctetString
- **WHEN** AVP-каталог RFC 5777 содержит `QoS-Parameters | 576 | 0 | OctetString`
- **THEN** генерируется `QosParametersAvp = Avp<576, 0, OctetString, ...>` без `struct QosParameters`

### Requirement: C++ keyword field identifiers

Если C++-идентификатор поля, образованный из имени AVP, совпадает с ключевым словом C++ (например, Class даёт class), генератор SHALL добавить суффикс Avp (classAvp) и сохранить его во всех обращениях к полю.

#### Scenario: Class keyword becomes classAvp
- **WHEN** сообщение содержит AVP Class
- **THEN** сгенерированное поле называется classAvp и компилируется как C++20

### Requirement: Reference code registries

Генератор SHALL читать `sources/*-registry.json` как отдельный validation-layer: schema 1, `applicationIds`, `commandCodes`, `avpCodes` (`code`, `vendor`, `name`, `dataType`, optional `aliases`) и result codes. Имя AVP SHALL приниматься, если оно равно `name` или одному из явно перечисленных `aliases` (для документированного разрешения коллизий имён, например Sh `User-Data` 702 → `Sh-User-Data`). Реестр SHALL NOT добавлять AVP/message в grammar и SHALL NOT генерировать C++ типы.

#### Scenario: Registry entries do not become generated types
- **WHEN** в TS 29.230 registry есть AVP, не используемый ни одной grammar
- **THEN** генератор не создаёт для него C++ тип

#### Scenario: Registry lookup is keyed by vendor and code
- **WHEN** AVP имеет vendor 0 и code 263
- **THEN** validator ищет запись по паре (0, 263), не смешивая vendor-0 и vendor-10415 namespace

### Requirement: Registry validation severity

`registry_issues` SHALL сообщать о неизвестном (vendor, code), name/dataType-mismatch, неизвестном Application-ID или command code. По умолчанию это warnings; `--strict-registry` SHALL завершать генератор `GrammarError` до записи файлов. Неиспользуемые записи реестра SHALL быть допустимы.

#### Scenario: Missing or mismatched registry row is a warning
- **WHEN** grammar содержит AVP, отсутствующий в реестре или с другим name/type
- **THEN** обычный запуск печатает `registry warning` и продолжает генерацию

#### Scenario: Strict registry mode blocks generation
- **WHEN** при `--strict-registry` найдено хотя бы одно расхождение
- **THEN** генератор не пишет headers и завершается ошибкой

#### Scenario: RFC 6733 registry is clean
- **WHEN** проверяется RFC 6733 grammar против `rfc6733-registry.json`
- **THEN** `registry_issues` возвращает пустой список

### Requirement: Multi-source grammar loading

Генератор SHALL по умолчанию загружать все `sources/*.md` и объединять их в одну `Grammar`. `--source` SHALL быть repeatable; структурные duplicate checks SHALL быть глобальными. Enum-каталоги и registry-файлы SHALL также загружаться по glob `*-enumerations.json`/`*-registry.json`.

#### Scenario: Default load uses all reviewed source files
- **WHEN** запущен генератор без `--source`
- **THEN** он читает все `sources/*.md` и склеивает AVP, groups и messages

#### Scenario: Duplicate across source files is rejected
- **WHEN** два source-файла объявляют один AVP code/vendor или имя
- **THEN** структурная validation сообщает GrammarError до записи

### Requirement: C++20 namespace syntax in message headers

Сгенерированный message-заголовок SHALL открывать namespace одной декларацией `namespace fastdiam::<interface>` и закрывать одним `}`. Вложенная форма с отдельными блоками `namespace fastdiam` и `namespace <interface>` SHALL NOT генерироваться. AVP-заголовки SHALL продолжать использовать `namespace fastdiam`.

#### Scenario: Message header uses a nested-namespace definition
- **WHEN** генерируется message-заголовок с interface `swx`
- **THEN** он содержит `namespace fastdiam::swx` и не содержит раздельных блоков `namespace fastdiam` и `namespace swx`

### Requirement: CCF PXY metadata

Парсер message CCF SHALL распознавать токен PXY в Diameter Header и SHALL сохранять его в MessageSpec. Генератор SHALL передавать пятым template-аргументом Message alias `ProxiablePolicy::Allowed` при наличии PXY и `ProxiablePolicy::NotAllowed` иначе.

#### Scenario: PXY required by CCF
- **WHEN** message CCF header содержит PXY
- **THEN** generated Message alias has ProxiablePolicy::Allowed

### Requirement: Generic RFC 6733 error-answer generation

Генератор SHALL выдавать один общий error-тип `fastdiam::any::ErrorAnswer` в `fastdiam/dictionary/messages/ietf/any/errorAnswer.hpp` (namespace `fastdiam::any`) как `Message<ErrorAnswerData, AnyApplicationId, AnyCommandCode, MessageType::Error, ProxiablePolicy::Allowed>`. В том же заголовке и namespace SHALL быть объявлен `fastdiam::any::ErrorAnswerData`; он SHALL использоваться как Data этого message. `ErrorAnswer` SHALL использовать `MessageType::Error`, `AnyApplicationId`, `AnyCommandCode` и `ProxiablePolicy::Allowed`. Отдельный `fastdiam/dictionary/messages/ietf/common/errorAnswerData.hpp` SHALL NOT генерироваться. Для отдельных Answer-binding SHALL NOT генерироваться `*Error`-алиасы в их заголовках.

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

### Requirement: RFC source fidelity

`Proxy-Info` SHALL содержать trailing *[ AVP ]; source citations SHALL указывать на определяющие разделы RFC 6733, а не §4.2. Wildcard остаётся source-only marker и не становится generated field.

#### Scenario: Proxy-Info keeps the RFC wildcard
- **WHEN** parse_source читает group `Proxy-Info` из rfc6733.md
- **THEN** последнее поле CCF — repeated `AVP`, а generated Data по-прежнему не содержит wildcard-поля
