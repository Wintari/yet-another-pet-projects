# Spec Delta

## ADDED Requirements

### Requirement: Diagnostic distinguishes unprobeable shapes from field limit

Если `fieldsCount` не может определить count из-за непробуемой формы агрегата (например, direct reference field), диагностика MUST назвать неподдерживаемую/непробуемую форму и MUST NOT сводиться только к сообщению о превышении `maxFields`. Если count пробуем и превышает `maxFields`, диагностика MUST упоминать `maxFields`.

#### Scenario: Reference field is reported as unsupported shape
- **WHEN** `fieldsCount<Body>()` is used for an aggregate with a direct reference field
- **THEN** compilation fails with a diagnostic naming the unprobeable shape (a reference field), not only the `maxFields` limit.

#### Scenario: Over-limit aggregate still reports maxFields
- **WHEN** `fieldsCount<Body>()` is used for an aggregate with more than `maxFields` direct fields
- **THEN** the compile-time diagnostic mentions `maxFields`.
