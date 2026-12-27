# Tasks

## 1. Message API

- [x] 1.1 Add arena last optional `ArenaPtr = {}` to both `Message::create` overloads; default arena allocated when empty; header validation before allocation.
- [x] 1.2 Remove free `makeMessage`; all tests/generated tests use `Type::create(...)`.
- [x] 1.3 Update `messageTests`: omitted, empty and explicit arena; header mismatch still empty.

## 2. Error factories

- [x] 2.1 Make all 14 Error subclass constructors private; add static `ErrorT::create(header, ..., ArenaPtr = {})`; base helper allocates in arena / default arena; remove `details::makeDecodeError`.
- [x] 2.2 Update every decoder call site (17) to `ErrorT::create(..., ArenaPtr(arena))` with arena last.
- [x] 2.3 Add `errorTests.cpp`: static_assert private constructors, create with provided and default arena, typed context access.

## 3. Verification

- [x] 3.1 Debug/ASan/Release ctest, clang-format, clang-tidy, cppcheck, generator --check.
- [x] 3.2 Update specs; `openspec validate --all --store fast-diam`; review diff; archive this change.
- [x] 3.3 Subsequent cpp_utils Arena PR and fastDiam Arena::create migration are tracked separately.