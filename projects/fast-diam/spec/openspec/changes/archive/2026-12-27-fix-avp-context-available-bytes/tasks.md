# Tasks

## 1. Tests first

- [x] 1.1 Extend `avpDecoderTests.cpp` duplicate-error check: `availableBytes() == 13` for AVP code 12 length 13 (was payload 5).
- [x] 1.2 Confirm existing invalid-length tests still assert `availableBytes() == 7` and `12`.

## 2. Implementation

- [x] 2.1 `avpDecoder.hpp`: `avpContextFromView` uses `avp.length()` for availableBytes.
- [x] 2.2 `error.hpp`: comment the unified `availableBytes` meaning; no layout change.

## 3. Verification

- [x] 3.1 Debug, ASan and Release ctest pass; clang-format, clang-tidy, cppcheck pass.
- [x] 3.2 `openspec validate --all --store fast-diam`; review diff; archive the change.