## Why

RFC 6733 audit found concrete deviations: Inband-Security-Id lost its MUST M-bit, the Vendor flag is not validated, CCF PXY information is dropped, the generic ERR answer schema is missing, Proxy-Info lost its wildcard, and source citations are wrong. The approved scope fixes the full RFC grammar, not only visible messages.

## What Changes

- Fix Inband-Security-Id MUST M and enforce V consistently with vendor.
- Parse PXY from CCF and carry it into generated messages; reject P where CCF does not allow it.
- Generate shared ErrorAnswerData and per-request <Request>ErrorAnswer types for RFC 6733 §7.2 E=1 answers.
- Restore Proxy-Info *[AVP] and correct RFC section citations.
- Document permissive ordering (7B) and Application-ID consistency as business-layer validation (8).

## Capabilities

### Modified Capabilities
- grammar-generator
- typed-messages

## Impact

Generator grammar inputs and output; Message template gains a PXY trait; generated headers gain error-answer types; README/spec updated. No dependency added.