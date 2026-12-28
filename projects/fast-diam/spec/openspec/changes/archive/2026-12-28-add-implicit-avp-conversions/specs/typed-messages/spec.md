# Spec Delta: typed-messages

## ADDED Requirements

### Requirement: Avp implicit value conversion

Не-grouped `Avp<...>` SHALL неявно приводиться к своему `ValueType`: `operator ValueType&() noexcept` и `operator const ValueType&() const noexcept`. Grouped `Avp` не SHALL получать неявную конверсию к `ValueType`.

#### Scenario: Scalar Avp reads as its value
- **WHEN** `uint32_t value = avp;` для не-grouped `Avp<Unsigned32>`
- **THEN** value равен значению avp без вызова get()

#### Scenario: String Avp reads as its value
- **WHEN** `UTF8String value = avp;` для `Avp<UTF8String>`
- **THEN** value является копией текущего UTF8String-значения.

### Requirement: Avp implicit value assignment

Не-grouped `Avp<...>` SHALL поддерживать `operator=(const ValueType&) noexcept`, эквивалентный `set(value)`, и возвращать `Avp&`. `Avp<StringValue>` SHALL также принимать `operator=(std::string_view)`. `Required<AvpT>` SHALL пробрасывать этот assignment. `Optional<AvpT>::operator=` SHALL выставлять `exists()=true` только при успешном set; при ошибке значение и presence остаются прежними. `set()` SHALL остаться bool-возвращающим.

#### Scenario: Scalar assignment through Avp
- **WHEN** `avp = 42u; uint32_t value = avp;`
- **THEN** get() равен 42, а assignment доступен и через Required.

#### Scenario: String assignment copies into the arena
- **WHEN** у привязанного string Avp выполняется `avp = std::string_view{"hello"};`
- **THEN** `get().view()` равен hello и указывает на bytes в арене.

#### Scenario: Optional assignment exposes presence
- **WHEN** отсутствующий Optional получает `optional = value;`
- **THEN** exists() становится true, а значение равно value.

#### Scenario: Failed string assignment preserves previous state
- **WHEN** у string Avp без арены выполняется assignment
- **THEN** прежнее значение сохраняется; для Optional exists() остаётся false.

### Requirement: Implicit leaf value construction

`UTF8String`, `DiameterIdentity`, `DiameterURI`, `IPFilterRule`, `OctetString` и `Time` SHALL быть copy-initializable из своего `std::string_view`, `std::span<const std::byte>` и `std::uint32_t` соответственно (конструкторы не explicit).

#### Scenario: Copy-initialization from view
- **WHEN** `UTF8String text = std::string_view{"x"};` (и аналогично для OctetString/Time)
- **THEN** создаётся значение с этим view/bytes/seconds.
