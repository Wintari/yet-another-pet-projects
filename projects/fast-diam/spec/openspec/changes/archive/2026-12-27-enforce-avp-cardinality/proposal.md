# Proposal

## Why

RFC 6733 §3.2/§10/§7.1.5 требует считать ошибкой превышение допустимого числа вхождений AVP: сейчас дубликат singular-поля принимается (а Grouped-поля сливаются), `Repeated` min/max не проверяются. Заодно в `Optional` остался дубль доступа: `get()` и `value()` делают одно и то же.

## What Changes

- AVP-декодер отклоняет второе вхождение `Required`/`Optional` поля с `AvpOccursTooManyTimesError` (maximum=1); `Repeated`-поля дубликатом не считаются.
- Для `Repeated<AvpT, Min, Max>` проверяются границы: меньше Min — `AvpOccursTooFewTimesError`, больше Max — `AvpOccursTooManyTimesError`; границы включительные.
- `AvpFieldLookup`/обёртки получают признак `isRepeated`, чтобы отличать допустимое повторение от дубликата singular-поля.
- Из публичного API `Optional` убирается `get()` (скрывается унаследованный); остаются `value()`, `valueOrNew()`, `set()`, операторы. Call sites/тесты переводятся на `value()`/`valueOrNew()`.
- Тесты и дельта-спеки `diameter-wire` и `typed-messages`.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `diameter-wire`: структурная валидация теперь включает кардинальность известных AVP.
- `typed-messages`: удаление `Optional::get()`; поведение кардинальности и ошибок.

## Impact

`core/include/fastdiam/core/avp.hpp`, `core/include/fastdiam/core/decoder/avpSchema.hpp`, `core/include/fastdiam/core/decoder/avpDecoder.hpp`, тесты; ранее принимавшиеся дубликаты singular-полей и нарушения Repeated min/max теперь отклоняются.