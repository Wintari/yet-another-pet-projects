# Spec Delta: diameter-wire

## ADDED Requirements

### Requirement: AVP error context preserves the available vendor

Когда `decodeAvpFrameMeta` создаёт `InvalidAvpLengthError` для AVP с установленным Vendor-битом и в буфере доступны минимум 12 байт заголовка, `error->avp().key().vendor()` SHALL равняться Vendor-ID из байтов 8..11, а `code()` SHALL равняться AVP Code. Если 12 байт заголовка недоступны, vendor неизвестен и может быть 0.

#### Scenario: Vendor survives a bad AVP length
- **WHEN** V-bit AVP с Vendor-ID 10415 имеет объявленную AVP Length меньше 12, но 12-байтный заголовок присутствует
- **THEN** `InvalidAvpLengthError::avp().key().vendor() == 10415` и `code()` равен AVP Code.
