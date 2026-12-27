# Tasks

## 1. Spec/tests

- [x] 1.1 Add spec delta for arena-owned set/decode and bool-returning set.
- [x] 1.2 Update avpTests for bound set copy, mutable source, empty/unbound behavior.
- [x] 1.3 Fix avpValueDecoder test to mutate wire after decode (actual copy test).

## 2. Implementation

- [x] 2.1 Move copyToArena to avp.hpp; make Avp::set return bool; copy string/octet in set.
- [x] 2.2 AvpTargetDecoder uses arena-owned adoption (no double copy); Optional::set returns bool/present only on success.
- [x] 2.3 Update all set call sites/nodiscard checks.

## 3. Verification

- [x] 3.1 Debug/ASan/Release ctest, clang-format, clang-tidy, cppcheck.
- [x] 3.2 openspec validate --all; archive this change.