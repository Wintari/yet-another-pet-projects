# static-hash Specification

## Purpose

Compile-time неизменяемая map для беззнаковых целочисленных ключей: детерминированный lookup по статически известному набору пар ключ → значение без runtime-инициализации.

## Requirements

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

### Requirement: Checked lookup

`find(key)` SHALL return a pointer to the stored value when `key` is present and `nullptr` otherwise. It SHALL compare the complete key, SHALL be `noexcept`, and SHALL remain valid for both present and absent keys. Lookup SHALL NOT modify the table and SHALL accept a key by value.

#### Scenario: Present key
- **WHEN** `find` is called with a key from the entries
- **THEN** it returns a pointer to that entry's stored value

#### Scenario: Absent key
- **WHEN** `find` is called with an integer key not present in the entries
- **THEN** it returns `nullptr` even if the hash of the key equals the hash of a present key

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

### Requirement: Duplicate and limit diagnostics

Repeated keys, unsupported key or value types, and a key count above `maxKeys` SHALL make the program ill-formed with a compile-time diagnostic. A valid set MAY use the full fixed limit of 1024 entries, including an empty set and a singleton.

#### Scenario: Duplicate keys
- **WHEN** two entries have equal keys
- **THEN** `makeMap` fails to compile with a duplicate-key diagnostic

#### Scenario: Over the configured limit
- **WHEN** N is greater than `maxKeys`
- **THEN** `makeMap` fails to compile with a diagnostic mentioning `maxKeys`

### Requirement: Deterministic construction for valid sets

For every set of N distinct supported keys with N ≤ `maxKeys`, `makeMap<Entries>()` SHALL successfully produce a table. A failed search for a low-capacity fast layout SHALL NOT make the translation ill-formed; construction SHALL fall back to a probing layout that handles any valid set. Lookup SHALL remain correct for both present and absent keys.

#### Scenario: Fast-path budget exhausted
- **WHEN** the limited search for a compact fast layout fails for a valid key set
- **THEN** the table still compiles and all entries remain findable

#### Scenario: Adversarial key set
- **WHEN** a valid key set makes probing chains long
- **THEN** construction still succeeds and lookup remains correct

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

### Requirement: Perfect capacity preference

When a perfect plan (`maxProbe == 1`) is found for the ordinary `4B` capacity, where `B = std::bit_ceil(N)`, `makeMap` SHALL spend the remaining search budget looking for perfect layouts at `2B` and `B`, and SHALL use the smallest perfect capacity it finds. If no perfect layout is found at a smaller capacity, it SHALL keep the perfect larger-capacity plan and SHALL NOT replace it with a non-perfect plan of any smaller capacity.

#### Scenario: Smaller perfect exists
- **WHEN** a perfect layout exists at `B` or `2B` within the remaining budget
- **THEN** the table uses the smallest such perfect capacity

#### Scenario: Only the larger perfect exists
- **WHEN** the search finds a perfect `4B` layout but no perfect smaller-capacity layout
- **THEN** the `4B` perfect plan remains selected

### Requirement: Bounded lookup

Every plan selected by `makeMap` SHALL record its `maxProbe`. Lookup SHALL check at most `maxProbe` consecutive slots from the home slot and SHALL return `nullptr` after those checks when the key is absent. The same bounded walk SHALL apply to every `maxProbe`, including `maxProbe == 1` (the home slot only) and large values; the compiler MAY unroll the loop because the bound is constant.

#### Scenario: Bounded absent lookup
- **WHEN** the selected plan has any `maxProbe` and the queried key is absent
- **THEN** `find` returns `nullptr` after at most `maxProbe` slot checks without reading beyond the recorded bound

#### Scenario: Large maxProbe remains bounded
- **WHEN** a valid plan has a large `maxProbe`, for example greater than five
- **THEN** `find` still finds every present key and rejects absent keys within the same `maxProbe` bound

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
