# Design: expand S6a ULR/ULA schema

## Evidence

- Официальный текст: 3GPP TS 29.272 V18.6.0 §7.2.3/§7.2.4; external AVPs — TS 29.229, TS 29.336, RFC 6733/7683/8583.
- Полное замыкание: 253 catalog rows, 55 group definitions; `AvpSchema<UlrData>::fieldCount == 29`, `UlaData == 18`, `SubscriptionDataData == 49`.
- Реалистичные fixture: 904 B ULR и 896 B ULA — без legacy и без repeater-заглушек: Vendor-Specific-Application-Id, Destination-Host, SGSN-Number, IMEI/MEID, два Supported-Features, Equivalent/Adjacent PLMNs, Proxy-Info, Route-Record, три APN-Configuration, GPRS-Subscription-Data с PDP-Context, AMBR и другие Subscription-Data поля.
- GPRS-Subscription-Data cardinality подтверждена по TS: `1*50{ PDP-Context }`.

## Decisions

- Граница схемы — все именованные поля TS 29.272 V18.6.0 ULR/ULA и их групповое замыкание; legacy-поля из старых capture удалены.
- Источник для generator layout остаётся в `ts29272.hpp`, чтобы не плодить новые заголовки.
- Wildcard AVP и wildcard-only Failed-AVP не моделируются: для них нет типизированного представления в текущем generator/core.

## Verification

- `ctest --test-dir build --output-on-failure` (11/11, включая `ExpandedSchemaRoundTrip`).
- `python generator/generate.py --check`, `runClangFormat.py`, `runClangTidy.py --build-dir build`, `runCppcheck.py --build-dir build`, `openspec validate --all --store fast-diam`.
- Локальный benchmark WSL g++10.5, CPU 9, 20k×30: decode ULR 532.545 ns, ULA 748.135 ns; encode ULR 214.010 ns, ULA 524.535 ns.
