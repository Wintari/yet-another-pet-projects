# Tasks

## 1. Tests first

- [x] 1.1 `messageTests.cpp`: static_assert that `Message` is not constructible from `(const DiamHeader&, const ArenaPtr&)`.
- [x] 1.2 `messageTests.cpp`: `Message::create` returns non-null for matching header; returns empty for mismatched header and for empty ArenaPtr; a null-arena call does not crash.

## 2. Implementation

- [x] 2.1 `message.hpp`: make constructor private; add public static `create` using arena allocate + placement-new + MessagePtr + required-group check.
- [x] 2.2 `message.hpp`/`decode.hpp`: makeMessage and decodeTypedMessageAfterHeader use `TypedMessageT::create`; remove duplicated materialization checks and `arena->create<Message>`.
- [x] 2.3 Confirm `BaseMessage` constructor remains protected; add `<new>` include; keep existing assertions as internal sanity.

## 3. Verification

- [x] 3.1 Debug, ASan and Release ctest pass (incl. OOM/materialization tests).
- [x] 3.2 clang-format, clang-tidy, cppcheck, generator --check, openspec validate --all --store fast-diam pass.
- [x] 3.3 Review diff; validate and archive the change.