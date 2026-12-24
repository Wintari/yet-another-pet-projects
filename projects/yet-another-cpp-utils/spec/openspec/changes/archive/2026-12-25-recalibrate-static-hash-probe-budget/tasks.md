# Tasks

- [x] 1.1 Restore the original 1× attempt budgets after the refactor: max tier 64.
- [x] 1.2 Replace all find branches with one maxProbe-bounded loop; remove fallback for >4.
- [x] 1.3 Update tests: budget constants, entries1024 maxProbe=4, remove redundant maxProbe=4 fixture.
- [x] 1.4 Update README/design; rerun full tests, lint, openspec validate.
- [x] 1.5 Benchmark maxProbe 5 and 6 (and inspect the random-set curve) to complete the graph.
- [x] 1.6 Re-run old-vs-new benchmark and update PR notes.
- [x] 1.7 Refactor buildPlan: extract `measureCandidate`, flatten perfect shrink; remove unnecessary `if constexpr`.

## Verification

- `ctest --test-dir build-optimize-probing --output-on-failure`: 32/32 passed.
- `clang-format --dry-run -Werror`, `clang-tidy --warnings-as-errors=*`, `python runCppcheck.py`: all exit 0.
- `probeNewPlan` minimum constexpr limit at 64 attempts after refactor: 942003 of 1048576.
- Old-vs-new metrics: `build-sim/compareResults.md`; depth curve: `build-sim/compareLevels.md`; random 4/5/6: `build-sim/compareRandomLevels.md`.