# Tasks

## 1. Tests first

- [x] 1.1 Add `generator/flagRulesTests.py` with unittest cases: each pair of single-letter columns overlapping must raise GrammarError; disjoint valid columns accepted; current `M V` style accepted.
- [x] 1.2 Run `python generator/flagRulesTests.py` before the code fix and confirm the conflict test fails.

## 2. Implementation

- [x] 2.1 `generator/generate.py`: remove the `len(category) > 1` guard from the overlap check.
- [x] 2.2 Re-run tests; run `python generator/generate.py --check`; ensure generated output unchanged.

## 3. Verification

- [x] 3.1 Run generator tests; Debug/ASan ctest and all standards checks from README; `openspec validate --all --store fast-diam`.
- [x] 3.2 Review diff; update README test run note if needed; archive this change.

## Workflow follow-up

- Commit on feature branch/PR; squash merge; verify + archive.