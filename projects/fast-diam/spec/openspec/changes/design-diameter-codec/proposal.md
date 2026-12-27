# Proposal

## Why

fastDiam — новый C++20-кодек Diameter. Нужен ясный контракт типизированного декодирования/кодирования, владения памятью, ошибок и генерации типов из официальных грамматик. Прежний черновик design change написан до интервью и противоречит принятым решениям; этот текст полностью заменяет его до дальнейшей реализации.

## What Changes

- Текущая граница — кодек «байты ↔ типизированное сообщение» и compile-time роутинг `decode<Registry>` через `MessageRegistry`; framing, транспорт, сессии, таймеры и DRA вне scope (Q01, расширено по решению пользователя).
- Wire-слой по RFC 6733: один вызов `decode` получает ровно одно полное сообщение, 20-байтный заголовок, AVP-фрейминг, RFC-типы значений, структурная проверка без исключений/RTTI.
- Политика флагов RFC-lenient: reserved биты игнорируются; явно запрещённые RFC комбинации и M-правила проверяются. Strict-режим не вводится (Q09.2).
- Владеющий DTO: `BaseMessage` владеет `Ptr<Arena>`; `Message<DataT, applicationId, commandCode, MessageType> : BaseMessage, DataT`; `MessageInfo<Message<...>>` даёт параметры для `as<TypedMessage>()`, который проверяет полный ключ `(applicationId, commandCode, R, E)`; одновременно один активный словарь (Q03, Q05).
- Ошибки: `Expected<BaseMessagePtr, ErrorPtr>`, первый ошибка останавливает разбор; иерархия `Error : DiamHeader, RefCounted<Error, ErrorDeleter>` с внутренним `ErrorCode` и ареной-владельцем и `as<ExactError>()`; Diameter Result-Code не входит в декодер (Q06).
- Модель полей: `Required<Avp<...>>`, `Optional<Avp<...>>`, `Repeated<AvpT, Min, Max>`; `Avp<Code, Vendor, ValueT, Flags, Mask>`; отдельные типы значения; арена для строк/октетов/групп/списков; числа inline (Q07–Q09).
- Грамматика — ревьюируемые CCF-блоки и каталог AVP из официальных RFC/3GPP с источниками; генератор живёт вне code repo, рядом с документацией контейнера; сгенерированный C++ коммитится, `--check` ловит дрейф (Q02, Q10).
- Первый вертикальный срез — узкий S6a ULR/ULA по TS 29.272 с нужными базовыми AVP (Q12).
- Сборка: C++20, header-only `fastdiam::core`, `cpp_utils` через FetchContent на закреплённом commit; без исключений и RTTI (Q11).

## Capabilities

### New Capabilities

- `diameter-wire`: 20-байтный заголовок, AVP-фрейминг, типы значений, структурная валидация, ошибки и encode/decode одного сообщения.
- `typed-messages`: типизированные тела, `as<TypedMessage>()`, владение ареной, `Avp`/`Required`/`Optional`/`Repeated`, Grouped и Enumerated.
- `grammar-generator`: вход из официальных грамматик, проверка словаря, детерминированная генерация C++ и первый срез S6a ULR/ULA.

### Modified Capabilities


## Impact

Код и тесты — в `projects/fast-diam/fast-diam/` (`core`, позднее `generated`); OpenSpec — в `projects/fast-diam/spec/`; генератор и исходники грамматик — в контейнере `projects/fast-diam/` вне code repo. Внешняя зависимость одна: `yet-another-cpp-utils` через FetchContent (pinned commit). Транспорт, сессии, сетевой диспетчер и полный набор 3GPP-приложений в этот change не входят.
