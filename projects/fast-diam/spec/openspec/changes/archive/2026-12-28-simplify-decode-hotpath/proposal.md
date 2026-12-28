# Proposal: simplify decode hot path

Убрать Expected/variant с per-AVP и per-value горячего пути: внутренние decode-функции возвращают ErrorPtr и пишут значение в out-параметр, а публичные decodeAvpFrameMeta/decodeAvpValue сохраняют старый Expected-контракт. Дополнительно убрать лишнее копирование ArenaPtr при создании Message. Вне scope: wire-поведение, внешние API, encode-алгоритм.

## Why

После basic hot-path cleanup VTune показывает 5.6% на std::variant teardown (Expected) и 9.8% на RefCounted<Arena>::release. Expected — удобный сахар на границе API, но внутри per-AVP цикла это лишняя альтернатива; ArenaPtr копируется при переходе decode → Message::create → BaseMessage.

## What Changes

- decodeAvpFrameMeta: новый always_inline decodeAvpFrameMetaInto(…, AvpFrameMeta&, offset) возвращает ErrorPtr; публичная Expected-обёртка остаётся.
- AvpValueDecoder<ValueT>::decode и AvpTargetDecoder используют ErrorPtr + out-параметр; публичный decodeAvpValue остаётся Expected.
- Message::create захватывает raw arena pointer, перемещает ArenaPtr в Message constructor/BaseMessage/MessageDeleter; ошибки и lifetime остаются прежними.
- Публичный результат decode и error-контракт не меняются.
