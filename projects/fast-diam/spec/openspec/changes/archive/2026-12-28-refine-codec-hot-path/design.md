# Design: refine codec hot path

## Evidence

- 519d88a → pre-patch current decode: 135.1→217.4 ns ULR, 101.8→155.7 ns ULA (g++10, CPU9, 20k×50, 5 rounds).
- #46/#47 ≈ 519; the jump appears at #48.
- Pre-patch current has out-of-line decodeAvpFrameMeta (nm 0x1e1, 5 calls); 519 has 0 calls. GCC inline dump shows inlining into AvpDecoder<...>::decode only in baseline.
- After the patch: order-rotated A/B, 6 rounds × 50 trials: decode 221.7→165.3 ns ULR (−25.4%), 162.7→123.5 ns ULA (−24.1%); vs 519 still +17%/+16%. vtune WSL after: compile/inlined decodeAvpFrameMeta hotspot is gone.

## Decisions

1. decodeAvpFrameMeta is always_inline for GCC/Clang. Its invalidLength/error construction is a cold noinline helper; frame bounds checks stay in order and get [[unlikely]].
2. Keep all validation points that define first-error ordering: per-AVP frame checks, flags check before dispatch, duplicate check before decoding the current AVP, unknown-mandatory after lookup. Do not defer these to a post-pass (would change which error wins). Only missing required and repeated min run after the loop (already).
3. Considered and rejected after A/B: seenMask tracking only non-repeated fields and removing AvpFieldLookup::isRepeated. It gave no measurable gain (ULR −0.8%, ULA +3.1% noise) and did not restore inline; left unchanged.
4. For FieldDecoder<Repeated>, guard maxValue check with if constexpr maxValue != size_t max; all current generated repeated fields are unbounded. Finite max keeps runtime check.
5. Add [[unlikely]] to error/termination branches in decodeAvpFrameMeta, AvpValueDecoder size failures, target/repeated field failures, top-level header/routing failures, and [[likely]] to known-field success branch and grouped writer success. Use always_inline only on decodeAvpFrameMeta; do not force-inline whole decoders. Error helpers invalidAvpValue/avpValueOutOfMemory are cold+noinline.
6. Leave two-pass encode intact (previous decision). Only branch hints on its truly exceptional failure guards; no validation/order changes.
7. Keep API and wire behavior identical. Tests cover duplicate-before-value and value-before-duplicate precedence plus unbounded repeated.

## Verification

- ctest (Debug and ASan/UBSan), clang-tidy, cppcheck, clang-format, generator --check, openspec validate.
- 20k×50 order-rotated g++10 benchmark vs pre-patch main and 519 baseline; VTune WSL hotspot check after patch.
