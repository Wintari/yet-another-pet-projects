# Spec Delta

## MODIFIED Requirements

### Requirement: Supported keys and values

Keys SHALL be values of unsigned integer types up to 64 bits, excluding `bool`; zero SHALL be accepted as a key. Values SHALL be structural literal types. The library SHALL NOT require `ValueT` to be default-constructible or to support copying or assignment. The template-argument object for `entries` SHALL own the values; the table SHALL NOT copy them, and `find` SHALL return a pointer to the corresponding value in that object.

#### Scenario: Values are shared through the template-argument object
- **WHEN** two table objects are produced from the same `entries` argument and look up the same present key
- **THEN** both return the same pointer to the value in the template-argument object, not a copy owned by either table

#### Scenario: Integer key widths
- **WHEN** `makeMap` is instantiated with distinct supported keys of an unsigned integer type up to 64 bits
- **THEN** lookup succeeds for all keys and returns the original values

#### Scenario: Zero key
- **WHEN** the entries contain the key `0`
- **THEN** `find(0)` returns the stored value and absence of `0` is still reported as `nullptr`

#### Scenario: Unsupported key type
- **WHEN** `makeMap` is instantiated with `bool`, a signed integral, floating-point, pointer or string key
- **THEN** the program is ill-formed with a compile-time diagnostic

#### Scenario: Value without a default constructor
- **WHEN** entries use a structural literal `ValueT` that has no default constructor
- **THEN** `makeMap` compiles and `find` returns pointers to the stored values
