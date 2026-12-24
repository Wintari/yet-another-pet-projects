# Spec Delta

## ADDED Requirements

### Requirement: Plan selection by worst probe

`yautils::makeMap<Entries>()` SHALL select, among the deterministic multiplier candidates examined within its compile-time budget, a plan whose maximum number of slots checked for a present key (`maxProbe`) is minimal. Average probe length SHALL NOT be the primary selection criterion. Candidate evaluation SHALL stop as soon as the candidate can no longer improve the best `maxProbe` already found.

#### Scenario: Lower worst probe wins
- **WHEN** one candidate has a lower `maxProbe` but a higher average probe count than another candidate
- **THEN** `makeMap` selects the candidate with the lower `maxProbe`

#### Scenario: Early rejection preserves the best plan
- **WHEN** a later candidate already exceeds the best recorded `maxProbe`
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

A non-perfect plan selected by `makeMap` SHALL record its `maxProbe`. For `2 <= maxProbe <= 4`, lookup SHALL check at most `maxProbe` consecutive slots starting at the home slot and SHALL return `nullptr` after those checks when the key is absent. For `maxProbe == 1`, lookup SHALL check only the home slot. When `maxProbe > 4`, lookup SHALL retain the correct linear-probing walk.

#### Scenario: Bounded absent lookup
- **WHEN** the selected plan has `2 <= maxProbe <= 4` and the queried key is absent
- **THEN** `find` returns `nullptr` after at most `maxProbe` slot checks without reading beyond the recorded bound

#### Scenario: Long-chain fallback
- **WHEN** a valid plan has `maxProbe > 4`
- **THEN** `find` still finds every present key and rejects absent keys using the unbounded linear probing walk