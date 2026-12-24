# Tasks

- [x] 1.1 Set attempt budgets to 0.75×: max tier 48; verify constexpr steps.
- [x] 1.2 Replace all find branches with one maxProbe-bounded loop; remove fallback for >4.
- [x] 1.3 Update tests: budget constants, entries1024 maxProbe=5, add/fix maxProbe=4 fixture.
- [x] 1.4 Update README/design; rerun full tests, lint, openspec validate.
- [x] 1.5 Benchmark maxProbe 5 and 6 to complete the graph.
- [x] 1.6 Re-run the four-metric old-vs-new benchmark and update the PR notes.

## Verification

- `ctest --test-dir build-optimize-probing --output-on-failure`: 32/32 passed.
- `clang-format --dry-run -Werror`, `clang-tidy --warnings-as-errors=*`, `python runCppcheck.py`: all exit 0.
- `probeNewPlan` minimum constexpr limit: 700756 of 1048576 with the 48-attempt budget after the helper refactor (744021 before it).
- Old-vs-new metrics re-run: `build-sim/compareResults.md`.
- MaxProbe 5/6 curve metrics: `build-sim/compareLevels.md`.
- [x] 1.7 Refactor buildPlan: extract `measureCandidate`, flatten perfect shrink; remove unnecessary `if constexpr`.
