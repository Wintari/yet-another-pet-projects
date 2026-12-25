# static-hash

## MODIFIED Requirements

### Requirement: Compile-time map construction

`yautils::staticHash::makeMap<Entries>()` SHALL accept a `std::array<std::pair<KeyT, ValueT>, N>` non-type template parameter and SHALL return an immutable table for those entries. The returned table type SHALL NOT be copy-constructible, move-constructible, copy-assignable or move-assignable. Construction SHALL happen at compile time. The returned table SHALL expose `find(KeyT)` and SHALL be usable in constant expressions and `static_assert`.

#### Scenario: Table in constant evaluation
- **WHEN** `makeMap<entries>()` is assigned to an `inline constexpr auto` variable
- **THEN** its entries can be found with `find` in `static_assert` and in a `constexpr` function

#### Scenario: Empty and singleton tables
- **WHEN** `Entries` has zero or one element
- **THEN** `find` returns the stored pointer for the singleton key and `nullptr` for every other key, while an empty table always returns `nullptr`

#### Scenario: Non-copyable table
- **WHEN** code tries to copy or move a table returned by `makeMap<Entries>()`
- **THEN** the program is ill-formed

### Requirement: Fixed maximum

`yautils::staticHash::maxKeys` SHALL be a public `inline constexpr std::size_t` equal to 1024 and SHALL be defined by the library, not by a CMake option. The maximum SHALL NOT be configurable with `CPP_UTILS_STATIC_HASH_MAX_KEYS`; `yautils::staticHash::makeMap` SHALL reject `N > 1024` at compile time with a diagnostic mentioning `maxKeys`.

#### Scenario: Public limit
- **WHEN** consumer code reads `yautils::staticHash::maxKeys`
- **THEN** the value is 1024 regardless of the CMake configuration

#### Scenario: Full limit accepted
- **WHEN** `yautils::staticHash::makeMap` is instantiated with 1024 distinct supported keys
- **THEN** the table compiles and every key can be found

#### Scenario: Over the limit
- **WHEN** `yautils::staticHash::makeMap` is instantiated with 1025 keys
- **THEN** the program is ill-formed with a diagnostic mentioning `maxKeys`

### Requirement: Plan selection by worst probe

Within its compile-time budget, `yautils::staticHash::makeMap<Entries>()` SHALL choose a deterministic candidate minimizing the maximum number of slots checked for a present key (`maxProbe`). Among equal `maxProbe`, it SHALL minimize the total number of successful probes; average probe length SHALL NOT override a higher `maxProbe`. Candidate evaluation SHALL stop once it cannot improve this ordering.

#### Scenario: Lower worst probe wins
- **WHEN** one candidate has a lower `maxProbe` but a higher average probe count than another candidate
- **THEN** `makeMap` selects the candidate with the lower `maxProbe`

#### Scenario: Equal worst probe uses lower average
- **WHEN** two candidates have the same minimal `maxProbe` and different average probe lengths
- **THEN** `makeMap` selects the candidate with the lower total number of successful probes

#### Scenario: Early rejection preserves the best plan
- **WHEN** a later candidate exceeds the best recorded `maxProbe`, or has reached it with a total probe count that cannot improve the best
- **THEN** that candidate is abandoned and the best recorded plan remains selected

## ADDED Requirements

### Requirement: Library-scoped public API and single header

All public `staticHash` API names SHALL be declared in namespace `yautils::staticHash`. The library SHALL expose both `makeMap` and `maxKeys` through the single public header `yautils/staticHash/map.hpp`. The previous `yautils/staticHash.hpp` header SHALL NOT be provided, and `maxKeys` SHALL NOT require a separate header.

#### Scenario: Namespaced public names
- **WHEN** consumer code includes `yautils/staticHash/map.hpp` and uses `yautils::staticHash::makeMap` and `yautils::staticHash::maxKeys`
- **THEN** the program is well-formed without importing any name into the `yautils` namespace.

#### Scenario: One public header exposes the full API
- **WHEN** a translation unit includes only `yautils/staticHash/map.hpp`
- **THEN** both `yautils::staticHash::makeMap` and `yautils::staticHash::maxKeys` are available.

#### Scenario: Legacy header is removed
- **WHEN** consumer code includes `yautils/staticHash.hpp`
- **THEN** the include is not part of the supported API and fails because that header no longer exists.
