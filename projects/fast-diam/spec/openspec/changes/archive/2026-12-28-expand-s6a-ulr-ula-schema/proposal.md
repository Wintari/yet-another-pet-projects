# Proposal: expand S6a ULR/ULA schema

## Why

Текущий источник грамматики — узкий вертикальный срез: только минимальные обязательные поля ULR/ULA. Он не представляет полноценные S6a-сообщения. Нужна полная именованная схема TS 29.272 V18.6.0 и реалистичный ~900-байтный benchmark, не опирающийся на legacy-поля старых захватов.

## What Changes

- Заменить узкий источник `s6a-ulr-ula.md` полным списком именованных полей ULR (TS 29.272 §7.2.3) и ULA (§7.2.4) и транзитивным замыканием grouped AVP: 253 AVP catalog rows, 55 group definitions.
- Покрыть новый набор encode/decode round-trip тестом новых top-level и вложенных полей.
- Построить два реалистичных spec-shaped fixture через typed API: 904 B ULR и 896 B ULA; прогнать локальный benchmark 20k×30, CPU 9.
- Исправить обнаруженный при проверке cardinality-баг `GPRS-Subscription-Data` PDP-Context: `1*50`, а не `10*50`.
- Обновить документацию генератора/README и отчёт по hot-path.

## Out of scope

- Legacy-поля из старых версий спецификации больше не включаются в strict TS 29.272 V18.6.0 схему.
- Обобщённый wildcard `*[AVP]` и wildcard-only `Failed-AVP`: текущая типизированная грамматика не представляет произвольные AVP. Все остальные именованные поля ULR/ULA включены.
- Другие Diameter-команды и полная валидация M-bit для каждого reused AVP.
