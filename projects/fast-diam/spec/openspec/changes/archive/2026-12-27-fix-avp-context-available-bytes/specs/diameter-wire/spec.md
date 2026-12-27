# Spec Delta: diameter-wire

## ADDED Requirements

### Requirement: AvpContext availableBytes has one meaning

`AvpContext::availableBytes()` SHALL означать число байт, доступных для AVP от его начала. Для разобранного AVP SHALL равняться `AvpFrameMeta::length()` (заголовок + payload, без padding). Для `InvalidAvpLengthError` SHALL равняться числу байт, оставшихся в буфере от начала AVP. Поле SHALL NOT означать размер payload `value().size()`.

#### Scenario: Post-frame error carries full AVP length
- **WHEN** AVP с 8-байтным заголовком и 5-байтным payload даёт `InvalidAvpValueError`
- **THEN** `error->avp().availableBytes() == 13`, а не 5.

#### Scenario: Invalid length error keeps remaining buffer size
- **WHEN** `decodeAvpFrameMeta` получает слишком короткий/длинный AVP
- **THEN** `error->avp().availableBytes()` равно числу байт буфера от начала AVP (как раньше).