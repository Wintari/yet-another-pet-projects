# Tasks

## 1. Tie-break
- [x] 1.1 Add lexicographic `(maxProbe, totalProbes)` selection to `buildPlan`.
- [x] 1.2 Change early rejection to strict `probes > bestMaxProbe` and add total-probe pruning for equal max.
- [x] 1.3 Recalibrate attempt budgets and document the new constexpr-step measurements.

## 2. Tests and docs
- [x] 2.1 Add fixtures/assertions proving equal-max candidates pick lower average; update budget constants and docs.
- [x] 2.2 Update README/design for tie-break and updated budgets.

## 3. Verification and benchmark
- [x] 3.1 Run full tests, format, clang-tidy, cppcheck, OpenSpec validation.
- [x] 3.2 Benchmark old vs new with average/median hit, worst hit, average/median miss, worst miss.
- [x] 3.3 Review diff and archive the change.

## Verification

- `ctest --test-dir build-optimize-probing --output-on-failure`: 32/32 passed.
- `clang-format --style=file --dry-run -Werror`: clean. `clang-tidy --warnings-as-errors=*`: exit 0. `python runCppcheck.py`: exit 0.
- `tests/staticHashTests.cpp`: tie-break fixture asserts the selected multiplier with maxProbe=2 and lower average probe; budget constant asserts updated to 0.95x values.
- Old-vs-new benchmark: `build-sim/compareResults.md` (avg/worst hit, avg/worst miss, memory, plan).
- `openspec validate`: pass.
