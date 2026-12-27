# Proposal

## Why

Для string/octet `Avp` поле `Arena*` было привязано, но `set()` лишь заменял view на входной буфер: буфер мог пережить своё время жизни. По решению пользователя и decode, и присваивание SHALL копировать строковые/октетные байты в арену, а view SHALL смотреть на копию.

## What Changes

- `Avp<StringValue/OctetStringValue>::set()` копирует непустые байты в привязанную арену и возвращает `bool`; при отсутствии арены/OOM возвращает false, прежнее значение не меняет.
- Decode пути для строк/октетов больше не копируют дважды: value-decoder возвращает arena-copy, а `AvpTargetDecoder` применяет её без повторного `set`-копирования; публичный `decodeAvpValue` сохраняет arena-copy.
- `Avp::set` всех leaf-типов и `Optional::set` возвращают `bool`; Optional выставляет presence только после успеха.
- Новый `copyToArena` перемещён в `avp.hpp`, общий для decoder и setter.
- Обновлены тесты (мутация исходного буфера после set/decode, unbound false, возвращаемые bool).

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `typed-messages`: арена-владеющие строковые/октетные значения после set/decode; bool-result set; presence только после успеха.

## Impact

`core/include/fastdiam/core/{avp,decoder/avpDecoder}.hpp`, тесты; публичный `set()` теперь возвращает bool.