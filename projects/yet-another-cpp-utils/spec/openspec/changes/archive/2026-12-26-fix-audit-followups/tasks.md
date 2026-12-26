# Tasks

## 1. staticHash: value constraints and duplicate check

- [x] 1.1 Remove `SupportedValue`/`valueOperationsAreConstexpr`; check duplicates via sorted keys only.
- [x] 1.2 Add regression for a structural literal value without default constructor; remove obsolete valueType compile-fail probe.
- [x] 1.3 Replace best-plan scalars with a `BuildPlan` value passed to measurement.

## 2. reflect: arbitrary limit and constraint gate

- [x] 2.1 Generate over-limit fixtures from `MAX_FIELDS + 1`; add `YAUTILS_REFLECT_TEST_LIMIT` guards in tests and verify limits 1, 8, 65.
- [x] 2.2 Add `AggregateBody` constraints to public entry points and index constraints to `getField`/`FieldType`; adjust compile-fail expectations for constraint failures.
- [x] 2.3 Collapse index-sequence helpers into lambdas; deduplicate reflect diagnostic string.

## 3. CMake and lint

- [x] 3.1 Rename public CMake alias/export to `yautils::<name>`; update install consumer, docs, and error hint.
- [x] 3.2 Create compile-fail probes as real OBJECT targets linked to the library target; rewrite `runCompileFail.cmake`.
- [x] 3.3 Re-enable three clang-tidy checks; add targeted NOLINTs for intentional moved-from tests.
- [x] 3.4 Fix `FreeBlock` size/alignment checks and boundary tests; bundle Arena geometry/source internally (already accepted before this change draft).
- [x] 3.5 Refactor resolver check fixtures into helper; rewrite READMEs to usage/capabilities/limits; add CI limits loop.

## 4. Verification

- [x] 4.1 Build and run full ctest at default limit: 51/51.
- [x] 4.2 Run reflect tests at limits 1 and 65: 19/19 each.
- [x] 4.3 Run clang-format, clang-tidy with re-enabled checks, cppcheck; all clean.
- [x] 4.4 Validate OpenSpec with `openspec validate --all` from the worktree spec root.

## Verification notes

- Clang 23.1.8, Ninja, Debug; compile-fail tests now build real object-target probes.
- CI updated to run reflect tests for `CPP_UTILS_REFLECT_MAX_FIELDS` 1, 8, 65.
