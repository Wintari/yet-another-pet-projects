# Design

## Context

См. `proposal.md`. Ранее `Message` уже получил приватный конструктор и `create(header, arena)`. Остались `makeMessage` и `details::makeDecodeError`, а 14 Error-классов имели публичные конструкторы.

## Decisions

### D1. Optional arena last, `ArenaPtr`

Обе перегрузки `Message::create` принимают `ArenaPtr arena = {}` последним параметром. Пустой `ArenaPtr` — сигнал «создать арену по умолчанию» (сейчас `makeArena()`, после PR cpp_utils — `Arena::create()`). Несуществующая/default арена не является ошибкой аргумента. `ErrorT::create` также получает `ArenaPtr` последним optional; `Error::createInArena` сам выделяет обычную арену при пустом значении. `ArenaPtr` передаётся по значению (move-friendly), а не сырой `Arena*` — владение и подсчёт ссылок остаются явными. Decode передаёт свою арену через `ArenaPtr(arena)` (включая случаи, где раньше был `.get()`).

### D2. Error factories

У каждого Error-класса: `static ErrorPtr create(header, ...поля конструктора..., ArenaPtr arenaValue = {}) noexcept`. Конструктор private, `friend class Error`; база `Error` содержит один protected `createInArena<ErrorT>(ArenaPtr, Args&&...)`, который при пустой арене делает `makeArena()` (позже `Arena::create()`), через `arena->allocate` + placement-new создаёт объект и упаковывает в `ErrorPtr`; при отказе — `std::terminate()`. `Arena::create<ErrorT>` не используется: requires-констрейнт `is_nothrow_constructible` не видит private ctor; кроме того, прежний helper сам делал placement-new через арену.

### D3. Один вход Message

`Message::create(hopByHopId, endToEndId, proxiable, retransmitted, ArenaPtr arena = {})` собирает header и вызывает `Message::create(header, std::move(arena))`. Обе перегрузки не дублируют проверку/создание: вторая делегирует первой. `makeMessage` удалён. В `create(header, arena)` проверка header идёт до возможной аллокации арены. Старый тест «пустая арена → пустой MessagePtr» заменён на проверку что пустая/пропущенная арена создаёт сообщение. Тест с явной ареной подтверждает overload с 5-м аргументом.

### D4. Не трогаем простые value-типы

`AvpKey`, `AvpContext`, `DiamHeader`, `AvpFrameMeta` остаются обычными value-типами/результатом decode; у них нет параллельного `make*` API. Внутренние `consteval details::makeFieldInfo`/`makeFieldInfos`/`makeFieldLookup`/`makeEntries`/`makeRequiredMask` — compile-time builders, не публичные дубликаты фабрик — оставлены. `decodeTests.cpp` имеет локальный тестовый helper `makeMessage`, не публичный API; не является дубликатом (при желании переименуем).

## Risks / Trade-offs

- Все прямые `Error(...)`-конструкции и `makeMessage`/`makeDecodeError` ломают компиляцию — цель. В коде/тестах проекта прямых Error-конструкций нет.
- Пустой ArenaPtr в Message::create теперь означает default-арену, а не ошибку; тесты и документация обновлены.
- Error factory при OOM арены терминейтит (как old makeDecodeError), потому что вернуть ErrorPtr без памяти нельзя; Message-фабрика возвращает пустой Ptr.
- Перенос арены в конец мог быть забыт в каком-то вызове; компилятор и полный прогон ловят сигнатуры.