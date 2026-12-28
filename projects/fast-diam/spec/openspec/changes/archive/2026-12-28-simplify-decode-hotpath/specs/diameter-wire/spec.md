# Spec Delta

## ADDED Requirements

### Requirement: Public decode result survives hot-path result internalization

Внутренняя замена Expected на ErrorPtr/out-параметр SHALL NOT менять публичный результат decodeAvpFrameMeta и decodeAvpValue: при успехе SHALL возвращаться то же значение, при ошибке — тот же конкретный Error и контекст. Публичные сигнатуры SHALL оставаться Expected-возвращающими.

#### Scenario: Public wrapper success
- **WHEN** decodeAvpValue или decodeAvpFrameMeta получает корректный ввод
- **THEN** Expected содержит то же типизированное значение, что и до изменения.

#### Scenario: Public wrapper error
- **WHEN** внутренний decoder возвращает ErrorPtr
- **THEN** публичная Expected-обёртка возвращает unexpected с тем же Error.
