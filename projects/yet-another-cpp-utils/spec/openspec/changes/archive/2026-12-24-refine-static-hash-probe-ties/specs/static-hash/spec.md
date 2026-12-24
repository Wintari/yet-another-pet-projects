# Spec Delta

## MODIFIED Requirements

### Requirement: Plan selection by worst probe

`yautils::makeMap<Entries>()` SHALL select, among the deterministic multiplier candidates examined within its compile-time budget, a plan whose maximum number of slots checked for a present key (`maxProbe`) is minimal. Among plans with equal minimal `maxProbe`, it SHALL select the one with the lowest total number of successful probes (the lowest average probe length). Average probe length SHALL NOT override a higher `maxProbe`.

Candidate evaluation SHALL stop as soon as the candidate can no longer improve this lexicographic `(maxProbe, totalProbes)` ordering.

#### Scenario: Lower worst probe wins
- **WHEN** one candidate has a lower `maxProbe` but a higher average probe count than another candidate
- **THEN** `makeMap` selects the candidate with the lower `maxProbe`

#### Scenario: Equal worst probe uses lower average
- **WHEN** two candidates have the same minimal `maxProbe` and different average probe lengths
- **THEN** `makeMap` selects the candidate with the lower total number of successful probes

#### Scenario: Early rejection preserves the best plan
- **WHEN** a later candidate exceeds the best recorded `maxProbe`, or has reached it with a total probe count that cannot improve the best
- **THEN** that candidate is abandoned and the best recorded plan remains selected