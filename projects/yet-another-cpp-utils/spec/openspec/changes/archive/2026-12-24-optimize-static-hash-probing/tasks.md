# Tasks

## 1. Plan model and naming
- [x] 1.1 Rename `PointerSwissMap` to `Map`, `swissMix` to `defaultMultiplier`, and remove remaining Swiss terminology.
- [x] 1.2 Store `hashMultiplier`, `slotsCount` and `maxProbe` in `BuildPlan`; parameterize `TableLayout` by `slotsCount`.

## 2. Max-probe optimizer
- [x] 2.1 Replace average-probe optimization with minimal-`maxProbe` search and early candidate rejection.
- [x] 2.2 Calibrate and document the increased attempt budgets under the default Clang constexpr limit.
- [x] 2.3 Implement leftover-budget perfect search at `2B` and `B` and keep the larger perfect when smaller is absent.

## 3. Lookup
- [x] 3.1 Implement the unrolled bounded lookup for `2 <= maxProbe <= 4` and fallback loop for `maxProbe > 4`.

## 4. Tests and docs
- [x] 4.1 Update and extend staticHash tests: plan fields, budget constants, maxProbe objective, early prune behavior where observable, perfect shrink/fallback, bounded lookup correctness.
- [x] 4.2 Update staticHash README and root README for new planning, naming, lookup and budgets.

## 5. Verification
- [x] 5.1 Run staticHash tests, full ctest, format/lint/cppcheck and OpenSpec validation.
- [x] 5.2 Review final diff; record results and archive change after acceptance.

## Verification

- `ctest --test-dir build-optimize-probing --output-on-failure`: 32/32 passed.
- `clang-format --style=file --dry-run -Werror`: clean for changed sources.
- `clang-tidy --warnings-as-errors=* -p build-optimize-probing` (expected, reflect, staticHash tests): exit 0.
- `python runCppcheck.py --build-dir build-optimize-probing`: exit 0.
- `openspec validate --all --store yet-another-cpp-utils`: 4/4.
