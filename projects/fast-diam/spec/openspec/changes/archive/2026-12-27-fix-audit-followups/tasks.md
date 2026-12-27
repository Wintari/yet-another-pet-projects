# Tasks

## 1. Tests first

- [x] 1.1 `avpTests.cpp`: add const `Optional` dereference checks for a leaf type and an enum type, plus `static_assert` that non-const/const `Optional<Avp<Enum>>` operators yield `EnumT`; verify the old code fails to compile / misses the const path before implementation.
- [x] 1.2 `encodeTests.cpp`: add a message with two-level `Required` grouped fields; call `encodedSize`/`encode` without touching them, then decode and round-trip; verify the test fails before the materialization fix.
- [x] 1.3 `avpFrameMetaTests.cpp`: add a V-bit AVP with declared length below 12 but a full 12-byte header; verify `InvalidAvpLengthError::avp().key().vendor()` is 10415 and code matches.

## 2. Implementation

- [x] 2.1 Change `Avp<EnumT>` to store `EnumT`, return it by reference from `get()`, and remove enum special cases from `Optional`; fix const `operator*` to return `get()`; verify 1.1 passes and unknown enum values survive.
- [x] 2.2 Materialize Required-grouped fields after arena binding in `bindArenaToData` via a details helper (declared in the single details block, defined later as `details::...`); verify 1.2 passes and recursive/lazy cases are covered.
- [x] 2.3 Read Vendor-ID before the length validation when 12 header bytes exist; add the 24-bit `commandCode` `static_assert` in `Message`; verify 1.3 passes.

## 3. Verification

- [x] 3.1 Build and run `ctest --test-dir build --output-on-failure`; all tests pass.
- [x] 3.2 Rebuild `build-asan` and run ctest under ASan+UBSan; all pass without reports.
- [x] 3.3 Run `runClangFormat.py` (check clean), `runClangTidy.py --build-dir build`, `runCppcheck.py --build-dir build`, `generator/generate.py --check`, and `openspec validate --all --store fast-diam`.
- [x] 3.4 Review the diff: only the three headers and the three test files are touched; two-pass encode, MSVC portability and `as<T>()` stay untouched.

## Workflow follow-up

- Commit on a fast-diam feature branch, push and open a PR; squash merge per project rules.
- Verify and archive the change; after archive re-run `openspec validate --all --store fast-diam`.