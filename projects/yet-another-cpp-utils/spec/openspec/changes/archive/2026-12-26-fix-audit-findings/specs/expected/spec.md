# Spec Delta

## ADDED Requirements

### Requirement: Monadic success preservation for wrapper-like value types

Для любого `ValueT`, допущенного ограничениями класса, успешные `mapError` и `orElse` MUST сохранять значение и состояние успеха, а любой выбранный ограничениями overload MUST быть well-formed. В частности, `ValueT`, совпадающий со специализацией `Unexpected`, `UnexpectTag` или `Expected`, MUST NOT переинтерпретироваться как альтернатива ошибки.

#### Scenario: Unexpected value survives mapError
- **WHEN** `mapError` is called on a successful `Expected<Unexpected<int>, int>`
- **THEN** the result is successful and holds the original `Unexpected<int>` value.

#### Scenario: UnexpectTag value survives mapError
- **WHEN** `mapError` is called on a successful `Expected<UnexpectTag, int>`
- **THEN** the result is successful and holds the original `UnexpectTag` value.

#### Scenario: Nested Expected value survives mapError and orElse
- **WHEN** `mapError` or `orElse` is called on a successful `Expected<Expected<int, int>, int>`
- **THEN** the expression is well-formed and the result is successful and holds the original nested value.

#### Scenario: Wrapper-like value survives in all value categories
- **WHEN** `mapError` or `orElse` is called on a successful `Expected<Unexpected<int>, int>` as `&`, `const&`, `&&` or `const&&`
- **THEN** every call is well-formed and returns a successful result holding that value.

### Requirement: Noexcept destruction of Expected and Unexpected

Деструкторы `Expected<ValueT, ErrorT>`, `Expected<void, ErrorT>` и `Unexpected<ErrorT>` MUST быть `noexcept`; `std::is_nothrow_destructible_v` для них MUST быть true, в том числе когда деструктор `ValueT` или `ErrorT` потенциально бросающий.

#### Scenario: Expected destructor is noexcept
- **WHEN** `std::is_nothrow_destructible_v<Expected<D, int>>` is checked for a `D` with `~D() noexcept(false)`
- **THEN** the trait is true.

#### Scenario: Unexpected destructor is noexcept
- **WHEN** `std::is_nothrow_destructible_v<Unexpected<D>>` is checked for such a `D`
- **THEN** the trait is true.
