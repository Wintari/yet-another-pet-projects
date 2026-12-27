# Design

## Context

См. `proposal.md`. Сейчас `avpContextFromView` передаёт пятым аргументом `avp.value().size()`, а `decodeAvpFrameMeta::invalidLength` — `bytes.size()`. Это два разных смысла.

## Decisions

### D1. availableBytes = «сколько байт доступно для AVP»

В `avpContextFromView` заменить `avp.value().size()` на `avp.length()`. Для корректно разобранного AVP `declaredLength == length`, поэтому `availableBytes == declaredLength`; padding не включается. Для ошибки длины остаётся `bytes.size()` — оценка доступного объёма.

### D2. Документация и тест

Добавить короткий комментарий к `AvpContext::availableBytes()` в `error.hpp`. В `avpDecoderTests.cpp` расширить проверку duplicate Error: второй AVP code 12 с payload `"again"` имеет длину 13 → `duplicateError->avp().availableBytes() == 13` (раньше было бы 5). Существующий тест `avpFrameMetaTests` для invalid-length с `availableBytes()==7/12` остаётся без изменений и подтверждает вторую часть контракта.

## Risks / Trade-offs

- Диагностическое значение для post-frame ошибок меняется (payload → full length); потребители, читавшие old payload size, должны использовать `value().size()` напрямую. [Осознанное изменение API ошибок, не wire.]
- `availableBytes` для invalid-length — всё ещё верхняя оценка (заявленная длина невалидна). [Зафиксировано в спеке.]