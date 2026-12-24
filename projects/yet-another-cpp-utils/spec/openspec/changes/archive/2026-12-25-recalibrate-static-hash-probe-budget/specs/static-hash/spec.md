# Spec Delta

## MODIFIED Requirements

### Requirement: Bounded lookup

Every plan selected by `makeMap` SHALL record its `maxProbe`. Lookup SHALL check at most `maxProbe` consecutive slots from the home slot and SHALL return `nullptr` after those checks when the key is absent. The same bounded walk SHALL apply to every `maxProbe`, including `maxProbe == 1` (the home slot only) and large values; the compiler MAY unroll the loop because the bound is constant.

#### Scenario: Bounded absent lookup
- **WHEN** the selected plan has any `maxProbe` and the queried key is absent
- **THEN** `find` returns `nullptr` after at most `maxProbe` slot checks without reading beyond the recorded bound

#### Scenario: Large maxProbe remains bounded
- **WHEN** a valid plan has a large `maxProbe`, for example greater than five
- **THEN** `find` still finds every present key and rejects absent keys within the same `maxProbe` bound
