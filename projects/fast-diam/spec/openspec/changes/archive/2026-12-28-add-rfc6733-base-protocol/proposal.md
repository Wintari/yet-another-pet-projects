## Why

RFC 6733 — обязательная база Diameter, но типизированная грамматика покрывала только S6a ULR/ULA и была привязана к одному числовому Application-ID на тип сообщения. Нужен полный Base Protocol: все AVP, семь командных пар, wildcard-поля и маршрутизация сообщений, у которых Application-ID задаёт приложение.

## What Changes

- Добавлена полная RFC 6733 грамматика: 49 AVP, 14 message-типов (CER/CEA, DPR/DPA, DWR/DWA, RAR/RAA, STR/STA, ASR/ASA, ACR/ACA), 8 новых наборов enum-значений и wildcard-поля.
- Application-ID в шаблоне Message становится типом: ApplicationId<Id> для фиксированных сообщений и AnyApplicationId для сообщений, чей Application-ID приходит из приложения.
- MessageRegistry сначала ищет exact-маршрут, затем any-маршрут; createWithApplicationId создаёт any-сообщение с runtime Application-ID.
- Неизвестные AVP в сообщениях с wildcard-полем сохраняются в Repeated<RawAvp>; strict-сообщения сохраняют прежнюю ошибку/пропуск.
- Генератор поддерживает metadata Application-Id: 0|any и CCF-поля *[AVP]/1*{AVP}; Class экранируется как classAvp.
- Сгенерированы 14 RFC 6733 message-заголовков и обновлён RFC AVP-заголовок.

## Capabilities

### New Capabilities

- отсутствуют

### Modified Capabilities

- `diameter-wire`
- `typed-messages`
- `grammar-generator`

## Impact

Затрагивает публичный C++ API Message/MessageInfo/MessageRegistry, сгенерированные заголовки fastdiam/avps/rfc6733 и fastdiam/messages/rfc6733, а также вход генератора. Числовые Application-ID теперь выражаются через ApplicationId<Id>; wildcard-поля используют новый публичный RawAvp.
