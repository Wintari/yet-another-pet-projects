# Spec Delta

## MODIFIED Requirements

### Requirement: Monadic operations

`Expected<ValueT, ErrorT>` MUST provide `map`, `mapError`, `andThen` and `orElse`. Value operations MUST propagate errors unchanged; error operations MUST propagate values unchanged. `andThen`/`orElse` MUST require callbacks that return an `Expected` specialization. `Expected<void, ErrorT>::orElse` MUST accept only callbacks returning an `Expected<void, OtherErrorT>` specialization and MUST NOT synthesize a value of another type on success.

#### Scenario: Mapping a value

- **WHEN** `map(f)` is called on an `Expected` holding a value
- **THEN** it returns an `Expected` carrying `f(value)`; on an error it returns an error with the same `ErrorT`.

#### Scenario: Chaining and recovering

- **WHEN** `andThen(f)` is called on a value or `orElse(f)` on an error
- **THEN** the callback is invoked with the stored outcome and its returned `Expected` is propagated.

#### Scenario: Mapping an error

- **WHEN** `mapError(f)` is called on an error
- **THEN** it returns an `Expected` whose error is `f(error)`; on a value it leaves the value unchanged.

#### Scenario: Void recovery preserves an empty success
- **WHEN** `orElse(f)` is called on a successful `Expected<void, ErrorT>` and `f` returns `Expected<void, OtherErrorT>`
- **THEN** the result is a successful `Expected<void, OtherErrorT>` and `f` is not called

#### Scenario: Void recovery cannot invent a value
- **WHEN** `Expected<void, ErrorT>::orElse(f)` is considered with a callback returning `Expected<ValueT, OtherErrorT>` where `ValueT` is not `void`
- **THEN** the call is ill-formed because a void success has no value to propagate
