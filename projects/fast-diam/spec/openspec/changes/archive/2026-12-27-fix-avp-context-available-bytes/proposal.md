# Proposal

## Why

`AvpContext::availableBytes()` сейчас означает разное: при `InvalidAvpLengthError` — число байт, оставшихся в буфере от начала AVP, а при последующих ошибках значения/флагов — `value().size()`. Одно имя с двумя шкалами измерения вводит в заблуждение.

## What Changes

- Для разобранного AVP `avpContextFromView` SHALL заполнять `availableBytes = avp.length()` (заголовок + payload, без padding); для `InvalidAvpLengthError` оставить доступные байты буфера.
- Добавить тест, что у ошибки значения для AVP длиной 13 байт `avp().availableBytes() == 13`, а не 5 (payload).
- Обновить дельту `diameter-wire` и комментарий к аксессору.

## Capabilities

### New Capabilities

Нет.

### Modified Capabilities

- `diameter-wire`: единая семантика `AvpContext::availableBytes()`.

## Impact

`core/include/fastdiam/core/decoder/avpDecoder.hpp`, `core/include/fastdiam/core/error.hpp`, `core/tests/avpDecoderTests.cpp`; меняется только диагностическое значение Error-контекста, не decode/wire-результат.