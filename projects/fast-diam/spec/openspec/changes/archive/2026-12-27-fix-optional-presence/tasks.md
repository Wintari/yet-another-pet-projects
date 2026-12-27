# Tasks

## 1. Tests first

- [x] 1.1 `encodeTests.cpp`: add scalar Optional checks — `value()` does not change exists; `valueOrNew()` sets it; `set()` and non-const `get()` set presence; const `get()` does not.
- [x] 1.2 `encodeTests.cpp`: add grouped checks — `value()` returns nullptr without creating; `valueOrNew()` creates and sets exists; const `operator->` uses value path (does not create), non-const uses valueOrNew path.
- [x] 1.3 Confirm existing encode/decode/round-trip tests still pass after `set()` starts marking presence.

## 2. Implementation

- [x] 2.1 `avp.hpp`: add `Avp<Grouped>::value()`/`valueOrNew()` (rename private pointer), map non-const/const `operator->`/`operator*`; successful materialization sets pointer only as before.
- [x] 2.2 `avp.hpp`: add `Optional::value()`/`valueOrNew()`, map operators; constrain and add marking `set()`/non-const `get()`; keep const reads side-effect free.
- [x] 2.3 Update existing call sites/tests if any rely on non-marking `set()`/non-const `get()`; verify Debug tests pass.

## 3. Verification

- [x] 3.1 Debug `ctest` all pass; ASan `ctest` all pass.
- [x] 3.2 `runClangFormat.py`, `runClangTidy.py --build-dir build`, `runCppcheck.py --build-dir build`, `generator/generate.py --check`, `openspec validate --all --store fast-diam` pass.
- [x] 3.3 Review diff; update spec and archive after verification.

## Workflow follow-up

- Commit on a feature branch/PR; squash merge; verify + archive the change.