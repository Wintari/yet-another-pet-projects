# Tasks

## 1. Expected: success preservation and noexcept destructors

- [x] 1.1 Add regression cases to `libs/expected/tests/expectedTests.cpp` for successful `mapError`/`orElse` with `ValueT = Unexpected<int>`, `ValueT = UnexpectTag` and nested `Expected<int, int>`, covering `&`, `const&`, `&&`, `const&&`; run `ctest --test-dir build-final -R cpp_utils_expected_tests` and verify the new cases fail before the implementation.
- [x] 1.2 Switch the value-preserving rewrap paths in `libs/expected/include/yautils/expected.hpp` to `std::in_place` tag construction (at least `mapErrorImpl` and `orElseImpl` success branches); verify the new Expected cases compile and pass without relying on converting constructors.
- [x] 1.3 Add compile-time assertions for nothrow destructibility with a `noexcept(false)` destructor type, add explicit `noexcept` to both `~Expected` specializations and `~Unexpected`, and verify the Expected test executable passes.

## 2. reflect: separate unprobeable shape from the field-limit diagnostic

- [x] 2.1 Change the `referenceField` EXPECTED diagnostic in `libs/reflect/CMakeLists.txt` to the new indeterminate-count message naming a reference field, and verify the compile-fail test passes after the code change.
- [x] 2.2 Add an `exceedsLimit` flag in `BodyInfo` computed with `canInitializeWithFields<Body, maxFields + 1>()` only when `count > maxFields`; use it for the `maxFields` assertion and add the combined indeterminate-count diagnostic in `fieldsCount`; verify that `referenceField`, `tooManyFields`, `tooManyRequiredFields` and all other reflect compile-fail tests pass.
- [x] 2.3 Verify the custom-limit configuration (`CPP_UTILS_REFLECT_MAX_FIELDS=8`) still rejects its compile-fail probes with the expected diagnostics.

## 3. Integration verification

- [x] 3.1 Rebuild `build-final` and run the full `ctest` suite, ASan and UBSan suites, then `openspec validate --all --store yet-another-cpp-utils`; all must pass.
- [x] 3.2 Review `git diff` for both repositories, confirm the staticHash implementation was not touched, and record the results in the change.

## Workflow follow-up

- Archive the change after the project review requirements are satisfied.

## Verification results

- Build: `build-final` 52/52, `build-mr3-asan` 52/52, `build-mr3-ubsan` 52/52 (clang 23.1.8).
- Custom reflect limit: `build-reflect8-final` reflect tests 19/19.
- Lint: `runClangFormat.py` exit 0; `runClangTidy.py --build-dir build-final` exit 0; `runCppcheck.py --build-dir build-final` exit 0 (cppcheck 2.23.0).
- `openspec validate --all --store yet-another-cpp-utils`: 8/8.
- Diff: only the expected and reflect files changed; `libs/staticHash` is untouched.

