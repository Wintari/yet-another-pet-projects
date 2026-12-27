# Tasks

## 1. Tests first

- [x] 1.1 Update `testArenaOversizedRequestUsesDedicatedBlock` / `testArenaOversizedAlignedRequestUsesDedicatedBlock` in `libs/allocators/tests/arenaTests.cpp` for dedicated-block success: pointer aligned, source not called, bump position unchanged; ctest shows the old expectations fail before the implementation.
- [x] 1.2 Update `testArenaSourceFailureFallsBackToHeapBlock`, `testArenaCreateObject`, `testArenaCreateArray` for heap fallback after source exhaustion: allocation succeeds, fallback regular block becomes current, source not retried for that request; ctest shows the old expectations fail before the implementation.
- [x] 1.3 Add tests for `alignment > blockAlignment`, `SIZE_MAX` overflow returning `nullptr` without a source call, dedicated block release on `reset()` and destruction (aligned deallocation exactly once), and source failure + fallback failure leaving the arena unchanged; all pass after implementation.
- [x] 1.4 Derive block-capacity boundaries in tests from `sizeof(details::ArenaBlockHeader)` and block geometry, not from a hard-coded 4088/4080; verify by a `static_assert`-free test build.

## 2. Implementation

- [x] 2.1 Extend `details::ArenaBlockHeader` with `heapAlignment` and add the single release dispatcher (source `releaseBlock` vs aligned `operator delete`); use it in `Arena::reset()` and `ArenaDeleter`; verify existing reset/ownership tests still pass.
- [x] 2.2 Implement the pre-allocation fit predicate with `worstFirstBlockPadding`, dedicated-block allocation (overflow-checked, aligned, non-bump), and heap fallback after `source.allocateBlock() == nullptr`; verify the updated and new arena tests pass under Debug.
- [x] 2.3 Document the fallback policy and the per-block header storage cost in `libs/allocators/README.md`; verify the described behavior matches the tests.

## 3. Verification

- [x] 3.1 Run the README Checks (configure, build, `ctest --test-dir build --output-on-failure`); all tests pass.
- [x] 3.2 Build with `-fsanitize=address,undefined -fno-omit-frame-pointer -fno-sanitize-recover=all` and run ctest; no sanitizer reports and all tests pass.
- [x] 3.3 Run `python runClangFormat.py`, `python runClangTidy.py --build-dir build`, `python runCppcheck.py --build-dir build`; clean.
- [x] 3.4 Review the final diff: only arena header, tests, allocators README and this OpenSpec change are touched; `git diff` shows no unrelated changes.

## Workflow follow-up

- Commit on a feature branch, push and open a PR in yet-another-cpp-utils; squash merge only after user review.
- Verify and archive this change after the PR is accepted.
- After merge, update the fastDiam FetchContent `GIT_TAG` to the merge commit, rerun fastDiam checks, and add a regression test for a leaf value larger than the regular block.