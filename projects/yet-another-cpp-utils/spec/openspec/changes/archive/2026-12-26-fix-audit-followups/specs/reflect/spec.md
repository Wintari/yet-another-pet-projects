# Spec Delta

## ADDED Requirements

### Requirement: Constraint-based rejection for invalid reflection inputs

Публичные entry points рефлексии SHALL быть ограничены: `BodyT`, не являющийся class aggregate, MUST NOT участвовать в overload resolution, а `getField`/`FieldType` с `Index >= fieldsCount<Body>()` MUST отсекаться constraints. Неподдерживаемые формы class-aggregate MUST оставаться ill-formed с диагностикой.

#### Scenario: Non-aggregate input does not satisfy requires
- **WHEN** a `requires` expression calls `fieldsCount<int>()` or `fieldsCount<int[3]>()`
- **THEN** the expression evaluates to false

#### Scenario: Out-of-range index does not satisfy requires
- **WHEN** a `requires` expression calls `getField<Index>(body)` with `Index >= fieldsCount<Body>()`
- **THEN** the expression evaluates to false

#### Scenario: Unsupported aggregate shape still diagnosed
- **WHEN** reflection is used on an aggregate with an array field or a reference field
- **THEN** compilation fails with a static_assert diagnostic describing the unsupported shape

## MODIFIED Requirements

### Requirement: Configurable field limit

`yautils::maxFields` SHALL be a public `inline constexpr std::size_t` configured by the CMake cache option `CPP_UTILS_REFLECT_MAX_FIELDS`, defaulting to 64. The option SHALL accept any positive integer. The generated field-access overloads and over-limit compile-time probes SHALL be derived from the configured `maxFields`; an aggregate with more than `maxFields` fields SHALL be diagnosed at compile time.

#### Scenario: Default limit
- **WHEN** `CPP_UTILS_REFLECT_MAX_FIELDS` is not set
- **THEN** `maxFields` is 64 and an aggregate with 64 fields is supported

#### Scenario: Custom limit
- **WHEN** CMake is configured with `CPP_UTILS_REFLECT_MAX_FIELDS=8`
- **THEN** `maxFields` is 8 and an aggregate with 9 fields is rejected at compile time

#### Scenario: Arbitrary positive limit
- **WHEN** CMake is configured with `CPP_UTILS_REFLECT_MAX_FIELDS=1` or `CPP_UTILS_REFLECT_MAX_FIELDS=65`
- **THEN** `maxFields` equals the configured value and the reflect test suite builds and passes