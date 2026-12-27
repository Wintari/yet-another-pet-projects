# Design

## Context

fastDiam — C++20-библиотека в code-репозитории `projects/fast-diam/fast-diam`. Источник принятых решений — `designQuestions.md` в контейнере проекта (Q01–Q12). Прежняя версия этого design superseded и не является контрактом.

На момент этой записи в `core` уже есть: CMake-каркас `fastdiam::core`, wire-типы (`wireTypes.hpp`), `DiamHeader` (`header.hpp`), `Avp`/`Required`/`Optional`/`Repeated` (`avp.hpp`) и тесты. Разбор и сборка сообщений, генератор и первый срез ещё не реализованы.

## Goals / Non-Goals

**Goals:**

- один быстрый кодек «байты ↔ типизированное сообщение»: `decode` одного полного сообщения и соответствующий `encode`;
- данные принадлежат сообщению через арену; типизированные поля доступны без RTTI и типа-тега;
- генерация C++-модели из ревьюируемых официальных грамматик;
- структурные ошибки с внутренним кодом без Diameter Result-Code; без исключений/RTTI;
- первый вертикальный срез — S6a ULR/ULA (TS 29.272) с нужными базовыми AVP.

**Non-Goals:**

- транспортный диспетчер, выбор ролей интерфейса, транспорт, framing/reassembly потока, сессии, таймеры, DRA;
- семантическая/TS-валидация (условные и XOR-правила) в `decode` — отдельная будущая фича;
- одновременная поддержка нескольких версий/профилей словаря одним декодером;
- полный набор 3GPP-приложений в первом релизе;
- `DecodeOptions`/strict-режим для reserved-битов.

## Decisions

### D1. Граница и первый срез (Q01, Q12)

Текущая граница — только кодек. Выбрано **A** для Q12: узкий S6a ULR/ULA (TS 29.272) и необходимые им AVP из базы RFC 6733; после него словарь расширяется. Альтернативы — только RFC 6733 base или весь S6a/S6d — дают либо меньше проверки 3GPP-типов, либо заметно больше грамматики до первого round-trip.

### D2. Грамматика и генератор (Q02, Q10)

Вход генератора — извлечённые из официальных RFC/3GPP CCF-блоки и каталог AVP в ревьюируемом текстовом виде со ссылками на документ, версию и раздел. PDF напрямую не читаются, рукописная TOML-схема не используется.

Генератор **не входит в code-репозиторий fastDiam**: он и исходные грамматики лежат в контейнере `projects/fast-diam/` рядом с документацией (предлагается `projects/fast-diam/generator/`). Сгенерированный C++ коммитится в fastDiam; `--check` перегенерирует и сравнивает с репозиторием, без timestamp и при стабильной сортировке. Следствие: CI fastDiam может запустить `--check` только если отдельно получит контейнер с генератором; иначе проверка остаётся локальной/pre-PR.

Первый срез — ULR/ULA; имя AVP-типа берётся из спецификации (`SupportedFeatures`), payload Grouped получает суффикс `Data` (`SupportedFeaturesData`). Суффикс `Avp` — только при реальном конфликте; для primitive AVP отдельный Data-тип не создаётся.

Реализация PR #35: `projects/fast-diam/generator/generate.py` читает `generator/sources/s6a-ulr-ula.md` (официальные CCF TS 29.272 V18.6.0 §7.2.3–7.2.4 и AVP RFC 6733/TS 29.272); это узкий набор: обязательные поля ULR/ULA, Destination-Host, Result-Code/Experimental-Result, ULA-Flags, SGSN-Number, Proxy-Info/Route-Record и их grouped-замыкание; остальные optional поля TS оставлены на расширение. Генератор валидирует источники, дубликаты, ссылки, циклы, min/max и ключи до записи, детерминированно сортирует вывод, форматирует его репозиторным clang-format и поддерживает `--check`. Вывод — `generated/include/fastdiam/generated/s6a.hpp` в `namespace fastdiam` (без вложенного `generated`): enum-ы, AVP-alias-ы с `flags`/`flagsMask`, `XxxData`, `Ulr`/`Ula`, `S6aRegistry`; цель CMake `fastdiam::generated` подключена. В источнике AVP-каталог содержит колонки AVP Flag rules (`Must`/`May`/`Should not`/`Must not`) из TS 29.272 §7.3.1.

### D3. Вход decode и выбор схемы (Q03, Q04)

`decode<Registry>(std::span<const std::byte>)` (и типизированный `decodeTypedMessage<T>`) получает ровно одно полное сообщение: 20-байтный заголовок + данные до `Message-Length`; длина span SHALL быть равна `Message-Length`. Буфер короче 20 байт — предусловие/framing-ошибка вызывающего, не `ErrorPtr`. Framing и накопление потока снаружи; helper `messageSize` пока не обязателен.

Схема тела выбирается одним активным словарём по полному ключу `(applicationId, commandCode, R, E)` из заголовка через compile-time `MessageRegistry<MessageTs...>` и `staticHash::makeMap`: `decode<Registry>` находит маршрут и вызывает типизированный decode с уже разобранным заголовком и той же ареной. Одновременно несколько версий/профилей не поддерживаются. Ключ входит в тип: `Message<DataT, applicationIdValue, commandCodeValue, MessageType>`; `MessageType` — `Request` (R=1,E=0), `Answer` (0,0) или `Error` (0,1). `MessageInfo<Message<...>>` — частичная специализация в ядре, извлекающая параметры из типа. `as<TypedMessage>()` (например, `as<Ulr>()`) сверяет тот же ключ с полями `DiamHeader`; отдельного runtime type tag нет. Неизвестный ключ — `ErrorPtr`.

### D4. Ошибки и граница валидации (Q06, Q09.2)

`decode` возвращает `yautils::Expected<BaseMessagePtr, ErrorPtr>`, работает fail-fast: первое нарушение останавливает разбор, возвращается один `ErrorPtr`. Порядок ошибок — порядок обхода парсера, не глобальный приоритет несмотря на RFC.

Ошибка имеет внутренний `ErrorKind`/`ErrorCode` и контекст, но **не Diameter Result-Code**: сопоставление с Result-Code/Failed-AVP делает более высокий уровень. Иерархия симметрична сообщениям: `Error` наследует `DiamHeader` и `RefCounted<Error, ErrorDeleter>`, содержит `ErrorCode` и `as<ExactError>()`; ошибка размещается в той же арене, что и сообщение, а `ErrorDeleter` удерживает `ArenaPtr` до завершения деструктора (он вызывает `~Error()`, а не `delete`); `makeDecodeError` создаёт ошибку через `arena->create<ErrorT>`; конкретные общие подклассы по виду нарушения (`MissingRequiredAvpError`, `InvalidAvpLengthError`, ...) несут типизированный контекст. Классы на каждое сообщение не генерируются.

Ошибок без разобранного заголовка нет: короткий буфер — предусловие; при `span.size() >= 20` заголовок есть всегда. `headerValid`/optional-заголовок не нужны.

`decode` сейчас проверяет границы, длины, version/length, флаги, unknown M-bit, ширину типов и присутствие всех `Required`-полей. Проверки cardinality/дубликатов (Optional max1, Required duplicates, Repeated min/max) и семантические TS-правила (XOR, условные требования, валидность enum-значения) отложены в будущую валидацию. Выбрана политика **A** Q06.6, а не отдельный validate-слой в текущем scope.

Флаги — RFC-lenient (Q09.2): reserved-биты заголовка и AVP игнорируются; явно запрещённые RFC комбинации (E в запросе, T в ответе, R+E) отклоняются; M-правила проверяются. Strict-режим/`DecodeOptions` сейчас не вводятся.

AVP-декодер использует `AvpSchema<DataT>` (файл `decoder/avpSchema.hpp`): compile-time `entries` с ключом `(vendor << 32) | code`, `yautils::staticHash::makeMap<entries>()`, метаданные полей (`key`) и compile-time `requiredMask` (из `FieldT::isRequired`, без `FieldTraits`). `decodeAvpField<DataT, index>` отмечает бит в `seenMask`; после прохода `requiredMask & ~seenMask` проверяет присутствие всех `Required`-полей. Разбор идёт одним проходом по AVP: lookup через staticHash, запись через специализации `FieldDecoder<Required/Optional/Repeated>` и `AvpValueDecoder<ValueT>` (без цепочки `if constexpr` по типам значений). `AvpContext` строится только в error-ветках (невалидные флаги/неизвестный mandatory AVP), не на успешном пути. Grouped AVP рекурсивно декодируется в `Data` в корневой арене через get-or-create `Avp::operator->`; ошибка любого вложенного поля возвращается как первый `ErrorPtr`. При создании `Message` конструктор вызывает `details::bindArenaToData`: `yautils::forEachField` проходит поля и вызывает `attachArena(Arena*)` у строковых/октетных/Grouped `Avp` и `Repeated`; вложенный `Data`, созданный `operator->`, биндится тем же helper. `decodeTypedMessage<TypedMessage>` сначала создаёт арену, затем проверяет заголовок и ключ через `MessageInfo`, создаёт `Message<...>` и заполняет Data; владелец передаёт наблюдающий `Arena*` (через `arena.get()`) во все decode-хелперы и ошибки. Заголовки декодера: `decoder/avpFrameMeta.hpp` (AVP-фрейминг, `decodeAvpFrameMeta`), `decoder/avpSchema.hpp`, `decoder/avpDecoder.hpp`; `decode.hpp` — публичная точка входа: `decodeDiamHeader`, `decodeTypedMessage` и роутер `decode<Registry>`.

После замеров диспетчеризация скалярных полей переведена с таблицы handler-функций на один X-macro список номеров `0..63` (`FASTDIAM_FIELD_DISPATCH_CASES`), раскрываемый в `switch (fieldIndex)` с `if constexpr (N < fieldCount)`; `static_assert(fieldCount <= 64)` фиксирует лимит `YAUTILS_REFLECT_MAX_FIELDS=64`. Ручных switch под сообщения нет. Значение `AvpSchema<DataT>::entries` — `AvpFieldLookup {index, flags, flagsMask}`, поэтому `staticHash::table.find` сразу возвращает индекс и метаданные для проверки флагов и jump table, без второго обращения к `AvpSchema::fields[index]`. Таблица handler-функций и `AvpFieldHandler` удалены.

### D5. Владение и типизированное сообщение (Q05)

Выбран владеющий DTO: весь декодированный контент лежит в арене; `ArenaPtr` (`Ptr<Arena>`) владеют только `BaseMessage` и `Error` (через deleter). Arena-aware поля (String/Octet/Grouped `Avp`, `Repeated`) хранят наблюдающий сырой `Arena*`. Результат не зависит от времени жизни входного буфера. `DiamHeader` — отдельный immutable тип. `BaseMessage` наследует `DiamHeader` и `RefCounted<BaseMessage, MessageDeleter>`, содержит `as<TypedMessage>()`; `MessageDeleter` владеет `ArenaPtr` и разрушает Message без `delete`. `Message` создаётся через `arena->create<TypedMessageT>(...)` и `MessagePtr<T>(raw)`, как Error. RefCounted::release переносит deleter в локальную переменную до вызова, поэтому арена остаётся жива на время деструктора Message и освобождает блок после него. `Message` не хранит отдельный `ArenaPtr`; сырой `Arena*` используется только при конструировании для bindArenaToData. `Message<DataT, applicationIdValue, commandCodeValue, MessageType>` наследует `BaseMessage` и `DataT`; например `using Ulr = Message<UlrData, 16777251, 316, MessageType::Request>`. `MessageInfo<Message<...>>` — системная частичная специализация, извлекающая ключ (генерируемый `MessageTraits` не нужен). `makeMessage<Ulr>(hopByHopId, endToEndId, proxiable = false, retransmitted = false)` создаёт сообщение: version=1, applicationId/commandCode из `MessageInfo`, R/E из `MessageType`, P/T из аргументов, hop-by-hop/end-to-end из аргументов. `messageLength` в DTO не хранится: decode читает его локально и валидирует, encode вычисляет и пишет в wire. `DiamHeader` — значение, заполняемое один раз (decode или makeMessage) и далее immutable. `commandFlags` — общие Command Flags заголовка (R/P/E/T + reserved), не `ULR-Flags`; `ULR-Flags` — обычный AVP в `UlrData`. Поскольку `BaseMessage` наследуется, деструктор должен быть виртуальным.

Альтернатива с borrowed view отвергнута: висячие view опаснее, а копирование килобайта дёшево. Владение через `yautils::intrusive::Ptr`/`RefCounted` (move-only) и `yautils::Expected`.

### D6. Поля, значения и хранение (Q07–Q09)

- Тело состоит из `Required<Avp<...>>`, `Optional<Avp<...>>`, `Repeated<AvpT, Min, Max>`. `Required` не добавляет данных; `Optional` даёт `exists()` и булево присутствие (отсутствие отличимо от пустого значения); `Repeated` без alias-ов.
- `Avp<Code, Vendor, ValueT, Flags, Mask>` хранит code/vendor/AVP-флаги как compile-time константы; параметры `Flags` и `Mask` имеют тип `AvpFlag` и задаются явно (`AvpFlag::None`, `AvpFlag::Mandatory | AvpFlag::Protected`). `operator|` для `AvpFlag` объявлен рядом с enum в `wireTypes.hpp`; `V` не хранится, а выводится из vendor. `AvpSchema<DataT>::fields[index].flags`/`flagsMask` читают `AvpType::flags`/`AvpType::flagsMask` из типа поля — без `AvpFieldFlagTable` и специализаций в generated-заголовке. `AvpFlag::Protected` — P-бит. Это выбранный Q09.4 вариант A; lookup по AVP делает `AvpSchema<DataT>` (staticHash) по ключу `(vendor << 32) | code`, а не trait по типам.
- Значения: все типы RFC 6733 §4.2–4.3; числовые — inline (без Arena*); `UTF8String`, `DiameterIdentity`, `DiameterURI`, `IPFilterRule`, `OctetString` — отдельные типы-обёртки (не alias-ы, поля приватные, конструкторы + view()), `Address` — getters `family()`/`bytes()`, `Time` — `secondsSince1900()`, `Enumerated` — сгенерированный `enum class`.
- `Avp` имеет частичные специализации по `ValueT` (Q09.5): для строк/октетов — view + наблюдающий `Arena*`; для Grouped — указатель на Data в арене + get-or-create `operator->` (не-const создаёт Data в арене, если указателя нет; const не создаёт). Классификация leaf-типов — явные tag-базы `StringValueTag`/`OctetStringValueTag`; concepts `StringValue`/`OctetStringValue` проверяют `std::derived_from`, reflect больше не читает их приватные поля.
- Grouped-тип — агрегат `XxxData`, все рефлексированные поля которого являются diameter-полями. Для явного признака введён базовый `DiameterTypeTag`: его наследуют специализации `Avp`, а через них `Required`/`Optional`; `DiameterField` проверяет `std::derived_from<FieldT, DiameterTypeTag>`. Сами `XxxData` не тегируются. Концепт `GroupedValue` перебирает поля через `yautils::reflect`.
- `Enumerated`: `enum class` с underlying int32/uint32; `Avp<Enum>` хранит обычное число и делает static_cast только при get/set; неизвестные значения сохраняются, валидация позже.
- Хранилище `Avp` приватно: leaf-значения доступны через `get()`/`set()`, enum — через `get()`/`set()` (underlying storage доступен только защищённо для `Optional`), `Optional` — `exists()`/`markPresent()`. `bindArena` и арена-поля — внутренние (friend-binder), не public API Avp. Публичные алиасы: `ErrorPtr = Ptr<Error>`, `MessagePtr<T> = Ptr<T>`, `BaseMessagePtr = Ptr<BaseMessage>`.
- `Repeated<AvpT, Min, Max>` (Q09.7 пересмотрено) хранит `yautils::intrusive::List<Node>` в арене, где `Node : AvpT, Link<Node>`, а также наблюдающий `Arena*`; compile-time `minCount`/`maxCount`, публичный API `size()`/`empty()`/`front()`/`begin()`/`end()`/`emplaceBack()` без арены. Binding выполняет внутренний helper; `emplaceBack()` при null arena возвращает nullptr. `decode` валидирует границы, затем добавляет узлы в порядке wire. Contiguous-span вариант отклонён после пересмотра: при outbound-заполнении он требует realloc/перестановки или большого запаса; вероятная рядоположность узлов делает list приемлемым.

`DiamHeader` хранит поля приватно; публичные getters (`version()`, `commandFlags()`, `commandCode()`, `applicationId()`, `hopByHopId()`, `endToEndId()`), конструктор из шести значений и `hasFlag()`. `bindArena`/`hasArena` не входят в публичный API `Avp`/`Repeated`: binding делает friend-helper `details::bindArenaToField`/`details::bindArenaToData`; наружу доступны `get()`/`set()` и get-or-create `operator->`.

Поля `Error` и контекст ошибок (`errorCode`, `offset`, `avp`, `missing`, `maximum`, `minimum`, `actual`, `declaredLength`, `actualLength`, `requestedBytes`) приватные; наружу — getters `errorCode()`, `offset()`, `avp()`, `missing()`, `maximum()`, `minimum()`, `actual()`, `declaredLength()`, `actualLength()`, `requestedBytes()`.

`Error` не выделяется через `new`: `makeDecodeError(Arena* arena, ...)` делает `arena->create<ErrorT>(..., ArenaPtr(arena))` и передаёт владение в `ErrorDeleter`. `ErrorDeleter` хранит `ArenaPtr`, вызывает `~Error()` и удерживает арену до конца; при последнем `ErrorPtr` арена освобождается. Так же устроен `MessageDeleter` для Message. `decodeTypedMessage` создаёт `ArenaPtr` до `decodeDiamHeader`; `decodeDiamHeader`, `decodeAvpFrameMeta`, `decodeAvpValue`, `decodeAvpFields` принимают наблюдающий `Arena*`.

`AvpFrameMeta`, `AvpKey` и `AvpContext` инкапсулированы: поля приватные, конструкторы принимают значения, наружу — getters (`code()`, `vendor()`, `flags()`, `length()`, `paddedLength()`, `value()`, `offset()`, `key()`, `declaredLength()`, `availableBytes()`).

### D7. Сборка и зависимости (Q11)

Интерпретация big-endian (`loadBigEndian<UIntT>`) живёт в `decoder/avpFrameMeta.hpp`: `std::bit_cast` из заполненного байтового массива и интринсики `__builtin_bswap16/32/64` (C++20). Один шаблон покрывает 2/3/4/8-байтные чтения; ширина типа указывается явно (без default-аргумента).

`fastdiam::core` — header-only CMake INTERFACE target (C++20, `-fno-exceptions -fno-rtti`, `-Wall -Wextra -Wpedantic`). Позже добавляется `fastdiam::generated` для сгенерированных заголовков.

`cpp_utils` подтягивается через CMake `FetchContent` с закреплённым commit `8bee5234dc353be5688231b10883cf27a8fbac02`; на время configure cpp-utils его `BUILD_TESTING` выключается, чтобы его тесты не попадали в наш ctest. Используются `yautils::expected`, `yautils::allocators`, `yautils::reflect`, `yautils::staticHash` (для compile-time таблиц `AvpSchema<DataT>`). Без вендоринга и установленного префикса; для офлайна — `FETCHCONTENT_SOURCE_DIR_CPP_UTILS`.

### D8. Производительность (Q09.3)

Численная цель пока не ставится; после прототипа benchmark на одном и том же железе/профиле с freeDiameter и go-diameter. Первые синтетические измерения repeated-хранилища выполнены локально и в репозиторий не входят. Они не являются end-to-end и не включают полный разбор AVP/копирование payload; выводы из них ограничены выбором представления.

### D9. Encode и compile-time routing (PR #34)

`encode.hpp` содержит `encodedSize(const TypedMessage&)` и `encode(const TypedMessage&, std::span<std::byte>)`. Размер — 20 байт заголовка + сумма AVP с их заголовками и padding. `AvpValueEncoder<ValueT>` специализирован по wire-типам, `FieldEncoder<Required/Optional/Repeated>` обрабатывает присутствие и списки, `AvpWriter<AvpT>` — leaf/grouped. Запись однопроходная с backpatch: Message-Length и AVP Length пишутся в заранее зарезервированные 3-байтные поля после тела; `storeBigEndian<UIntT>` находится рядом с `loadBigEndian` в `decoder/avpFrameMeta.hpp`. V-бит выводится из vendor; `AvpFieldInfo::flags` (Must-биты) и `flagsMask` (Must + Must not) вычисляются из `AvpType::flags`/`AvpType::flagsMask` — 4-го и 5-го параметров `Avp<Code, Vendor, ValueT, Flags, Mask>`. Обязательные (Must) биты выставляются и проверяются, Must-not проверяются как 0; May и Should-not в текущую маску не входят (Should-not не жёсткий запрет). Decoder проверяет известный AVP через `(avp.flags() & flagsMask) == (flags & flagsMask)` и возвращает `InvalidAvpFlagsError`. `AvpFlag` живёт в `wireTypes.hpp`; `operator|` даёт читаемую комбинацию.

Для контролируемого выделения `decode<Registry>(message, SourceT&)` и `decodeTypedMessage<T>(message, SourceT&)` принимают `yautils::allocators::BlockSource`; benchmark использует `BlockAllocator<4096, 4096, 1024>` — один chunk 1024 блока по 4096 байт. Overload создаёт ArenaPtr через `makeArena(source)`, результат возвращает блоки в тот же pool при освобождении.

`MessageRoute` хранит `DecodeFunction`; `MessageRegistry<MessageTs...>` строит `std::array<std::pair<uint64_t, MessageRoute>>` и `staticHash::makeMap`. Ключ: `(applicationId << 32) | (commandCode << 2) | MessageType`. `decode<Registry>` создаёт арену, разбирает `DiamHeader` один раз, ищет маршрут в таблице, при отсутствии возвращает `UnknownMessageTypeError`, иначе вызывает route с тем же header/arena. `decodeTypedMessage` разделён на `details::decodeTypedMessageAfterHeader` и создающий арену entry. Список сообщений — не runtime registration, а type pack в сгенерированном заголовке: `using Registry = MessageRegistry<Ulr, Ula, ...>`.

## Layout и расположение деталей

В каждом заголовке внутренние детали собраны в одном `namespace details` в верхней части файла; если определению нужен публичный тип, в блоке объявляется функция, а определение позже пишется как `details::...` без повторного открытия namespace. Поля структур с данными упорядочены по убыванию выравнивания: `Address`, `DiamHeader`, `AvpContext`, `AvpFrameMeta`, `Error`, `InvalidMessageLengthError`, `AvpOccursTooManyTimesError`, `AvpOccursTooFewTimesError`. Суммарные `sizeof` этих типов не изменились (они уже были минимальны для своего выравнивания); неупорядоченный хвостовой padding и padding наследуемых баз/шаблонов остаются неизбежными.

## Risks / Trade-offs

- [Два прохода Repeated] → остаются для подсчёта/валидации cardinality; сам Repeated хранится в intrusive list, узлы добавляются вторым проходом.
- [Арена монотонна: старые блоки при росте/перезаписи не освобождаются] → узлы intrusive list аллоцируются один раз; рост списка не требует realloc.
- [Классификация leaf-типов по форме через reflect сломалась бы после приватизации полей] → введены явные tag-базы `StringValueTag` и `OctetStringValueTag`; новые wire-типы должны явно наследовать соответствующему тегу.
- [Ошибка парсера без Result-Code] → вызывающий обязан сам построить ответ; зато нет ложной связи с RFC-кодами.
- [Семантическая валидация отсутствует в decode] → это зафиксированный scope; будущая валидация отдельным слоем.
- [Один активный словарь] → смена профиля/версии — отдельный декодер; одновременная поддержка версий вне scope.
- [`--check` требует генератор вне code repo] → локальная/pre-PR проверка; для CI нужно отдельно подключить контейнер.
- [FetchContent требует сеть на configure] → закреплённый commit; офлайн override; зависимость одна.
- [`Error` наследует `DiamHeader` безусловно] → короткий буфер не возвращается как Error, его проверяет вызывающий до `decode`.

## Migration Plan

Заменить тексты proposal/spec/design/tasks этого change (старые считаются superseded). Уже существующие core-заголовки и тесты не откатывать; дальнейшие задачи implementation — по tasks.md. Старый design-артефакт и review.md удаляются из change.
