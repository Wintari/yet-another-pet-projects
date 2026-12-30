# Design: tolerate unknown AVPs and return message plus error

## Decisions

1. Новый результат: `using DecodeResult = std::pair<BaseMessagePtr, ErrorPtr>` and `template<class MessageT> using MessageDecodeResult = std::pair<MessagePtr<MessageT>, ErrorPtr>`. First element is message, second error (Go-style). `auto [message, error] = decode...;`.
2. Success is exactly `{message, {}}`: error pointer is null; no Error object is allocated or returned. Header/routing errors that occur before a body schema/message exists return `{nullptr, error}`.
3. After `MessageT` is materialized, AVP-level errors are returned alongside it: `{message, error}`. The message remains usable for extracting Session-Id, Origin-Host, Origin-Realm for an error answer.
4. Both `BaseMessage` and `Error` own their own `ArenaPtr` to the same reference-counted arena. Either may be destroyed first; the other keeps the arena alive until the last pointer is released. No extra arena/copy is created for the pair.
5. `AvpDecoder::decode` keeps one local `ErrorPtr firstError`; a helper stores an incoming error only when `firstError` is null. All later errors are ignored. On success it returns `{}`, never a success sentinel.
6. Unknown mandatory AVP: construct `UnknownMandatoryAvpError` for the offending AVP, record as first error if none, skip the AVP, continue at the next AVP (padded length). An unknown optional AVP retains existing ignore/wildcard behavior.
7. Unknown mandatory is the only recoverable AVP-level diagnostic: record the first error, skip the AVP by padded length and continue scanning (including after a nested grouped error). Other AVP-level errors (invalid flags, duplicate, invalid value, too many/too few, grouped child error other than unknown mandatory) stop the scan as before, but return the already recorded first error if one exists. Invalid AVP framing/length or out-of-memory also stop the scan, retaining the first error and any partially materialized message.
8. Point 3 is deliberately out of scope. RFC 6733 §7.5 says a Failed-AVP SHOULD contain the offending AVP and MAY carry the Grouped hierarchy (up to the nested error); it does not say the entire outer Grouped AVP is unsupported. This change does not reclassify the outer group or synthesize a Failed-AVP path: nested failure carries the existing `UnknownMandatoryAvpError` context for the nested AVP.
9. `decodeDiamHeader` and `decodeAvpValue` keep their existing `Expected<..., ErrorPtr>` signatures: the new pair contract applies to message decode outputs.

## Tests

- Success: message != nullptr, error == nullptr; count error factory allocations (no Error created).
- Unknown mandatory between required fields: both pointers non-null; fields before and after decoded; error is `UnknownMandatoryAvpError` with correct code/vendor/offset.
- Two errors in wire order: first error kept, later ones ignored.
- Both message and error remain valid after the other pointer is dropped; arena released after last.
- Existing error-order tests switch to structured binding; malformed framing still stops scanning.
- Nested unknown mandatory inside known Grouped: error context is the nested AVP. No outer-group reclassification/Failed-AVP synthesis.
