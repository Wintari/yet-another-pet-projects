# Tasks

## 1. Toolchain

- [x] 1.1 `CMakeLists.txt`: add pinned googletest FetchContent (gmock/install off).
- [x] 1.2 `core/tests/CMakeLists.txt` and `generated/tests/CMakeLists.txt`: link every test target against `GTest::gtest_main`, keep add_test names.
- [x] 1.3 Exclude `_deps` TU and GoogleTest headers from runClangTidy/runCppcheck; note gtest in README.

## 2. Migrate tests

- [x] 2.1 Convert all 10 test mains to `TEST(Name, All)`; numeric exits → gtest fatal failure; remove `return 0`.
- [x] 2.2 `avpTests.cpp`: replace all runtime `assert(expr)` with `ASSERT_TRUE(expr)`; keep compile-time `static_assert`s.
- [x] 2.3 Add `<gtest/gtest.h>` includes; keep existing helpers and static assertions; verify tests build with `-fno-exceptions -fno-rtti` and pass.

## 3. Verification

- [x] 3.1 Debug ctest and ASan ctest pass.
- [x] 3.2 Configure and run Release build (NDEBUG) ctest; all pass.
- [x] 3.3 clang-format, clang-tidy, cppcheck, generator --check, `openspec validate --all --store fast-diam` pass; review diff; archive.

## Workflow follow-up

- Commit on feature branch/PR; squash merge; verify + archive.