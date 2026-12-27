# Proposal

## Why

После перевода `Message` на приватный конструктор и `Message::create` в проекте остались дублирующие свободные фабрики: `makeMessage`, `details::makeDecodeError`. Публичные конструкторы 14 классов ошибок позволяют обходить инварианты (`ErrorDeleter`/арена, контекст) и дублируют создание. Пользователь попросил распространить фабричный подход на ошибки и убрать `make*`-дубликаты.

## What Changes

- У всех 14 `Error`-подклассов конструктор private; публичный `static ErrorPtr create(header, ...контекст..., ArenaPtr arena = {})`. `Error::createInArena` централизует allocate + placement-new, при пустой арене создаёт арену сам (как Message), при нехватке памяти — `std::terminate()` (поведение старого `makeDecodeError`).
- `details::makeDecodeError` удаляется; все вызовы заменяются на `ErrorT::create(..., ArenaPtr(arena))`. В decode передаётся исходная арена, чтобы Error и Message разделяли её.
- `makeMessage` удаляется: логика перенесена в перегрузку `Message<T>::create(hopByHopId, endToEndId, proxiable = false, retransmitted = false, ArenaPtr arena = {})`.
- Обе перегрузки `Message::create` принимают арену последним необязательным аргументом (`ArenaPtr = {}`); при пустой арене фабрика создаёт обычную арену сама. `create(header, arena = {})` сначала проверяет header, затем выбирает/создаёт арену.
- `BaseMessage` ctor остаётся protected. Тесты: `errorTests.cpp` (static_assert приватных конструкторов, create с явной и дефолтной ареной), `messageTests.cpp` (оба overload без арены, с пустой ArenaPtr, с явной ареной).

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `typed-messages`: статические `Message::create` с необязательной ареной; удаление `makeMessage`.
- `diameter-wire`: ошибки создаются только `ErrorT::create`; `makeDecodeError` удалён; арена необязательна и последняя.

## Impact

`core/include/fastdiam/core/{error,message,decode}.hpp`, `decoder/{avpDecoder,avpFrameMeta}.hpp`, тесты. Прямые вызовы конструкторов ошибок и свободных `makeMessage`/`makeDecodeError` перестают компилироваться; это цель.