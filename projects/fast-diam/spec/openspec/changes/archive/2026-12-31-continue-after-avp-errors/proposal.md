# Proposal: continue after AVP errors

## Why

После включения общего `ErrorPtr&` нет причины останавливать разбор на AVP-ошибке: она уже записана как первая, а оставшиеся поля можно дочитать для частичного сообщения. Исключение — потеря границы AVP внутри текущего уровня.

## What Changes

- Все AVP-level ошибки (invalid value/flags, duplicate, missing required, repeated min, unknown mandatory, OOM) сохраняют только первую ошибку в общем `ErrorPtr&` и позволяют продолжать разбор.
- Invalid AVP length/framing останавливает только текущий (вложенный) уровень; родитель продолжает после конца этого Grouped AVP.
- `bool stop` и специальная классификация UnknownMandatory убираются; OOM — обычная ошибка общего sink.

## Capabilities

### Modified Capabilities

- `diameter-wire`: first-error accumulation without stopping on AVP errors; framing stops current level only.

## Impact

`decoder/avpDecoder.hpp` — сигнатуры decode-цепочки с `void` и `ErrorPtr&`; обновлены тесты продолжения после invalid value.
