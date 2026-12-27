# Tasks

## 1. Согласованный дизайн и инфраструктура

- [x] 1.1 Зафиксировать ответы Q01–Q12 в `projects/fast-diam/designQuestions.md`; переписать proposal/spec/design/tasks под них; удалить superseded review.md.
- [x] 1.2 Создать корневой CMake-каркас C++20 с INTERFACE-целью `fastdiam::core`, `-fno-exceptions -fno-rtti`, тестами; benchmark — локальная проверка вне репозитория.
- [x] 1.3 Подключить `cpp_utils` через FetchContent с commit `8bee5234dc353be5688231b10883cf27a8fbac02`; на время configure отключать его тесты; проверить сборку без установленного cpp-utils.
- [x] 1.4 Обновить `README.md#Checks`: configure/build/ctest/clang-format/clang-tidy/cppcheck; документировать offline override FetchContent.
- [x] 1.5 Убрать лишний `libs/`: библиотеки лежат подпапками в корне (`core`); benchmark-файлы не входят в репозиторий.

## 2. Wire-значения и полевой слой

- [x] 2.1 Ввести самостоятельные `UTF8String`, `DiameterIdentity`, `DiameterURI`, `IPFilterRule`, `OctetString`, `Address`, `Time`, числовые типы; проверить, что они не alias-ы общего view.
- [x] 2.2 Реализовать концепты `StringValue`/`OctetStringValue` через явные tag-базы и частичные специализации `Avp<Code,Vendor,ValueT>` для строк и октетов. (пересмотрено при инкапсуляции wire-типов)
- [x] 2.3 Реализовать `Avp<Code,Vendor,ValueT>` (code/vendor compile-time), `Required`, `Optional(exists(), bool)`, `DiamHeader`/`CommandFlag`; покрыть статическими и runtime-тестами.
- [x] 2.4 Ввести `DiameterTypeTag` и `DiameterField = derived_from<..., DiameterTypeTag>`; `GroupedValue` через рефлексию всех полей; `Avp<..., Data*>` c get-or-create `operator->`.
- [x] 2.5 Реализовать `Repeated<AvpT, Min, Max>`: IntrusiveList узлов в арене, `Arena*`, min/max, begin/end/front, `emplaceBack()` без аргументов; включить в `GroupedValue`-тест. (пересмотрено — PR #11/#12)
- [x] 2.7 Инкапсулировать wireTypes: private value/family/bytes/secondsSince1900, конструкторы и getters; leaf classification через tag-базы. (PR #21)
- [x] 2.6 Локально выполнить имитирующий repeated-benchmark для array count-then-fill vs list; снять write/read на 1–10 элементах. Benchmark-файлы и результаты — локальная проверка, не коммитятся.

## 3. Ошибки, заголовок и decode

- [x] 3.1 Ввести `ErrorCode`, базовый `Error : DiamHeader, RefCounted<Error>`, `Ptr<Arena>`, `as<ExactError>()` и общие подклассы по видам нарушений; тесты ключевых видов. (PR #5)
- [x] 3.2 Реализовать разбор 20-байтного DiamHeader: version, Command Flags, 24-bit Command Code, applicationId, hopByHopId, endToEndId; Message-Length валидировать локально (не хранить); проверять Version 1 и ровно Message-Length. `DiamHeader` immutable. (PR #5, уточнено PR #9)
- [x] 3.3 Реализовать AVP-фрейминг: code/flags/length, V-bit+Vendor-ID, 4-байтное выравнивание, границы, padding; тесты truncated/invalid length. (PR #6)
- [x] 3.4 Реализовать leaf value-типы RFC 6733 §4.2–4.3 (числа, строки, октеты, Address, Time, Enumerated) и хранение в арене; enum Avp хранит underlying. (PR #7)
- [x] 3.4.1 Реализовать декодирование Grouped-значений: вложенные AVP, карта полей Data, рекурсия. (PR #10)
- [x] 3.5 Реализовать AVP-декодер, проверку присутствия Required, unknown M-bit и ширины типов; fail-fast `decodeTypedMessage<TypedMessage>` → `Expected<Ptr<TypedMessage>, Ptr<Error>>`; без частичного DTO. Cardinality/duplicate validation отложена. (PR #10, упрощено позже)
- [x] 3.6 Реализовать `Message<DataT, applicationIdValue, commandCodeValue, MessageType>` с `MessageType::{Request,Answer,Error}` и системным `MessageInfo<Message<...>>` для `as<TypedMessage>()`; `makeMessage<TypedMessage>(hopByHopId, endToEndId, proxiable, retransmitted)` заполняет header; проверка mismatch → nullptr. (PR #9)
- [x] 3.6.1 Убрать `messageLength` из `DiamHeader` (wire-only), сделать оставшиеся поля const; `commandFlags` хранит общие флаги заголовка, а `ULR-Flags` — отдельный AVP. (PR #9)
- [x] 3.22 Переименовать AvpView → AvpFrameMeta, parseAvpView → decodeAvpFrameMeta (файл/тест/цель тоже). (PR #33)
- [x] 3.21 Убрать default template argument у loadBigEndian; все ширины указывать явно (`<std::uint32_t>`, `<std::uint64_t>`, `<std::uint16_t>`). (PR #32)
- [x] 3.20 avpFrame.hpp → avpFrameMeta.hpp (тест/цель тоже), структуры с private/protected полями → class с явным public-наследованием. (PR #31)
- [x] 3.19 Объединить loadBigEndian/loadBigEndian64 в `loadBigEndian<UIntT>` в avpFrameMeta.hpp через bit_cast+`__builtin_bswap*`; std::byteswap-ветка убрана. (PR #29, #30)
- [x] 3.18 Убрать микрохедеры arena.hpp/envelope.hpp; `decodeDiamHeader`/`decodeTypedMessage` перенести в `decode.hpp`; `decodeAvp` → `decodeAvpFrameMeta`. (PR #28)
- [x] 3.17 Убрать FieldTraits/AvpFieldKind; хранить isRequired на обёртках, собирать requiredMask и ставить seenMask внутри decodeAvpField; сравнивать маски после прохода. Cardinality/duplicates отложить. (PR #27)
- [x] 3.16 Переписать декодер на `AvpSchema<DataT>`/`staticHash::makeMap`, однопроходный разбор и специализации `AvpValueDecoder`/`FieldDecoder`; разложить decoder по `decoder/`. (PR #25)
- [x] 3.15 Скрыть `Optional::markPresent`, приватизировать `BaseMessage::arena` и `ErrorDeleter::arena` (getters/helper); владение ареной оставить только у Message/Error. (PR #23)
- [x] 3.14 Инкапсулировать AvpFrameMeta/AvpKey/AvpContext: приватные поля, конструкторы и getters. (PR #22)
- [x] 3.13 Владеющий `ArenaPtr` только у `BaseMessage` и `Error` (через deleter); arena-aware поля и decode-хелперы используют наблюдающий `Arena*`. `decodeTypedMessage` создаёт арену до заголовка, `makeDecodeError` использует `arena->create`, `ErrorDeleter` удерживает арену и вызывает `~Error()`. (PR #20, уточнено после ревью)
- [x] 3.12 Инкапсулировать поля Error и конкретных ошибок: приватные значения, getters errorCode()/offset()/context getters. (PR #17)
- [x] 3.11 Сделать BaseMessage::arena protected; decoder использует локальную арену. (PR #16)
- [x] 3.10 Инкапсулировать поля DiamHeader: конструктор и геттеры; скрыть bindArena/hasArena из публичного API Avp/Repeated (friend internal helper). (PR #15)
- [x] 3.9 Инкапсулировать хранилище Avp/Optional: get()/set()/hasArena()/markPresent/underlyingValue; ввести алиасы ErrorPtr, MessagePtr<T>, BaseMessagePtr. (PR #14)
- [x] 3.8 Реализовать reflection-bind Arena для всех arena-aware полей при Message/Grouped создании и get-or-create `Avp<Grouped>::operator->`. (PR #12)
- [x] 3.7 Закрепить RFC-lenient флаги: reserved игнорируются, запрещённые комбинации дают Ptr<Error>; проверить отсутствие strict-режима. (PR #5/#6)

- [x] 3.23 Реализовать encode: encodedSize/encode, AvpValueEncoder, FieldEncoder, backpatch Message-Length/AVP-Length, padding, M/P flags metadata (PR #34).
- [x] 3.26 Убрать namespace generated (типы прямо в fastdiam), убрать лишние fastdiam:: в generated-заголовке; MessageKind → MessageType. (PR #36)
- [x] 3.25 Перенести AVP-флаги в 4-й параметр Avp (AvpFlag flags), а маску валидации — в 5-й (flagsMask); правила Must/May/Should not/Must not в source; `AvpSchema` читает из типа, decoder проверяет `(actual & mask) == (expected & mask)`. Удалены AvpFieldFlagTable и generated-специализации. (PR #36)
- [x] 3.24 Реализовать MessageRegistry, маршрутный ключ, decode<Registry> через staticHash и выделение decodeTypedMessageAfterHeader (PR #34).

## 4. Генератор вне code repo

- [x] 4.1 Собрать ревьюируемые CCF/AVP-источники для первого среза: S6a ULR/ULA (TS 29.272) и необходимые базовые AVP RFC 6733; сохранить документ/версию/раздел в каждом. (PR #35; узкий набор полей ULR/ULA — обязательные поля и необходимые группы, полный TS-набор расширяется позже)
- [x] 4.2 Реализовать Python-генератор (stdlib) с парсером входных файлов, проверкой уникальности/ссылок/циклов/min-max и ошибками до записи.
- [x] 4.3 Сгенерировать C++20: AVP-типы, `XxxData`, поля `Required`/`Optional`/`Repeated`, привязку по полному ключу; имена из спецификации, Data-суффикс для Grouped. (PR #35)
- [x] 4.4 Реализовать детерминированный вывод и `--check`; два запуска дают одинаковые байты, изменённый вход → ненулевой код.
- [x] 4.5 Хранить генератор/грамматики в контейнере проекта вне fastDiam; сгенерированный C++ коммитить в fastDiam; документировать запуск.
- [x] 4.6 Добавить цель сборки `fastdiam::generated` и скомпилировать сгенерированные заголовки с C++20, -fno-exceptions, -fno-rtti.
- [x] 4.7 Сгенерировать активный словарь и `decode(span) -> Expected<BaseMessagePtr, ErrorPtr>` по полному ключу через `decodeTypedMessage<TypedMessage>()`; неизвестный ключ → UnknownMessageTypeError. (PR #35: `S6aRegistry`, `decode<S6aRegistry>`)

## 5. Encode, первый срез и приёмка

- [x] 5.1 Реализовать encode типизированного сообщения: Message-Length, AVP-длины, padding, тот же активный словарь. (PR #34; ULR/ULA acceptance — 5.2 и generator slice)
- [x] 5.2 Покрыть ULR и ULA референсными byte-примерами: decode → typed поля → encode → decode эквивалентен. (PR #35, `s6aTests.cpp`; также routing и generated M-bit).
- [x] 5.3 Покрыть структурно битые примеры (длина, обязательный AVP, неизвестный M-bit, запрещённые флаги) и lenient-поведение дубликата (last-wins); первый Ptr<Error> без частичного DTO.
- [x] 5.4 Проверить владение: после освобождения входного буфера поля сообщения валидны; арена живёт вместе с BaseMessage/Error.
- [x] 5.5 Прогнать ctest, clang-format, clang-tidy, cppcheck; при потребности ASan/UBSan; локально выполнить первый benchmark на согласованном железе/профиле (вне репозитория). (PR #37)
- [x] 5.7 Interop: openDiameter 1.0.7-i и go-diameter читают наши ULR/ULA; openDiameter ULA round-trip разбирается нашим decoder. Bench: fastDiam with BlockAllocator<4096,4096,1024> vs openDiameter 1.0.7-i and go-diameter; результаты и методика в benchmarks/README.md. (PR #37)
- [x] 5.8 Arena-owned Message через MessageDeleter (паттерн ErrorDeleter): arena->create вместо intrusive::make; убрать дублирующий ArenaPtr-поле; AvpContext — только в error-ветках. (PR #38; cold hints PR #39)
- [x] 5.9 Заменить handler-таблицу скалярных полей на X-macro switch по индексу 0..63 и упаковать `index/flags/flagsMask` в `AvpFieldLookup`; замеры pinned: X-macro + FieldLookup быстрее handler baseline; ASan/ctest/clang-format/clang-tidy/cppcheck зелёные.
- [x] 5.10 Свести весь `namespace details` каждого core-заголовка в один блок вверху и упорядочить поля структур по убыванию выравнивания (Address, DiamHeader, AvpContext, AvpFrameMeta, Error и производные); пройти `-Wpadded`-аудит.
- [x] 5.6 После закрытия всех пунктов — openspec verify, отметка tasks, архивация change.
