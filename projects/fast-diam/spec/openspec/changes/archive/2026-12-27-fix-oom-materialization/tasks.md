# Tasks

## 1. Tests first

- [x] 1.1 `encodeTests.cpp`: after failed `details::bindArenaToData(data, nullptr)` assert it returns false, required-group pointer stays `nullptr`, `requiredGroupedFieldsMaterialized(data)` is false; after bind with a real arena both become true and the group is materialized. Verify the test fails to compile before the bool return is added.
- [x] 1.2 `encodeTests.cpp`: verify successful normal message construction/encode/decode still passes with the new bool-returning helpers (existing required-group tests).
- [x] 1.3 `materializationOomTests.cpp` + CMake: deterministic allocation-failure coverage for `makeMessage`, lazy optional `operator->` (no `exists()`, retry succeeds), and `decode` returning `OutOfMemoryError`; control run returns `MissingRequiredAvpError`.

## 2. Implementation

- [x] 2.1 `avp.hpp`: make bind/materialization helpers return `bool`; add const readiness helper; change `Avp<Grouped>::operator->` to publish `value` only after successful recursive bind.
- [x] 2.2 `message.hpp`/`decode.hpp`: check `requiredGroupedFieldsMaterialized` in `makeMessage` (return empty `MessagePtr` on failure) and after message creation in `decodeTypedMessageAfterHeader` (return `OutOfMemoryError` on failure).
- [x] 2.3 Keep success-path behavior unchanged: `makeMessage`/`decode` tests and `encodedSize`/`encode` round trips pass.

## 3. Verification

- [x] 3.1 Debug `ctest` all pass; rebuild ASan `ctest` all pass.
- [x] 3.2 `runClangFormat.py`, `runClangTidy.py --build-dir build`, `runCppcheck.py --build-dir build`, `generator/generate.py --check`, `openspec validate --all --store fast-diam` pass.
- [x] 3.3 Review the diff: only `avp.hpp`, `message.hpp`, `decode.hpp`, `encodeTests.cpp`, `materializationOomTests.cpp`, `core/tests/CMakeLists.txt` and OpenSpec artifacts are touched.

## Workflow follow-up

- Commit on a feature branch, open PR, squash merge; verify and archive the change after merge.