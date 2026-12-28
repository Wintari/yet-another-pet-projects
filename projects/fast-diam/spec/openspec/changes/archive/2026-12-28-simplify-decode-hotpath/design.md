# Design: simplify decode hot path

## Decisions

1. Публичные decodeAvpFrameMeta и decodeAvpValue не меняются. Их Expected-результат собирается на границе из EncodeResult? нет: из ErrorPtr + out-значения.
2. decodeAvpFrameMetaInto — always_inline; ErrorPtr==nullptr означает успех; out заполняется только при успехе. InvalidAvpLengthError остаётся cold/noinline helper.
3. AvpValueDecoder<ValueT>::decode(header,avp,arena,ValueT& out) → ErrorPtr. Все специализации (числа, строки, octet, Address, Time, enum) переведены; invalidAvpValue/avpValueOutOfMemory стали обычными ErrorPtr-функциями. AvpTargetDecoder больше не строит Expected, а сразу получает значение в локальную переменную.
4. decodeAvpValue(…) остаётся публичной Expected-обёрткой вокруг value-decoder. Тесты старого API не меняются.
5. Message::create запоминает Arena* до перемещения ArenaPtr; конструктор Message принимает ArenaPtr by value и raw Arena*, перемещает владение в BaseMessage/MessageDeleter и использует raw pointer для bindArenaToData. Это убирает одну пару addRef/release на сообщение.
6. Порядок ошибок и ownership-семантика не меняются.

## Measured (g++10 WSL, CPU9, 20k×50, order-rotated A/B)

- Expected removal vs previous hot-final: decode ULR 160.8→132.9 ns (−17.4%), ULA 118.8→107.2 ns (−9.7%).
- ArenaPtr move vs Expected-free: decode 132.5→123.2 (−7.0%), 107.3→98.5 (−8.2%); encode ULR/ULA 30.7→35.4 / 20.8→25.2 ns — g++ codegen regression (ULA encode body 538→2697 B). Windows Clang shows no encode regression: 36.9→33.9 / 20.8→20.8 ns.
- Final vs 519d88a: decode ULR 134.7→117.2 (−13.0%), ULA 101.0→96.8 (−4.2%); encode ULR 30.7→34.6, ULA 21.5→25.0. Sum of four op medians 287.9→273.6 ns (−5.0%).
- WSL VTune: decodeAvpFrameMeta gone; Expected/std::variant teardown was 5.6% before Expected removal.
