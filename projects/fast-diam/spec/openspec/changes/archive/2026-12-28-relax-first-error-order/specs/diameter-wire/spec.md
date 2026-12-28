# Spec Delta: diameter-wire

## REMOVED Requirements

### Requirement: Structural validation preserves first-error order
**Reason**: RFC 6733 §7 допускает implementation-dependent порядок обнаружения ошибок; stricter wire-order SHALL был нашим лишним ограничением. Hybrid-декодер может встретить ошибку позднего scalar AVP раньше ошибки ранее идущего grouped AVP, и это соответствует RFC.
**Migration**: См. «Decode reports the first error detected by its implementation».

## ADDED Requirements

### Requirement: Decode reports the first error detected by its implementation

При наличии нескольких ошибок decode SHALL возвращать только одну — первую ошибку, обнаруженную реализацией. Порядок обнаружения ошибок MAY зависеть от реализации, в том числе между ошибками внутри grouped-поля и ошибками в другом AVP (RFC 6733 §7). После обнаружения ошибки разбор прекращается.

#### Scenario: Error inside an earlier grouped AVP need not win
- **WHEN** grouped AVP с ошибкой встречается в wire раньше другого ошибочного AVP
- **THEN** decode MAY вернуть ошибку любого из этих AVP, если именно её реализация обнаружила первой.

#### Scenario: Exactly one error is returned
- **WHEN** сообщение содержит несколько независимых ошибок
- **THEN** результат содержит один ErrorPtr, а не набор ошибок.
