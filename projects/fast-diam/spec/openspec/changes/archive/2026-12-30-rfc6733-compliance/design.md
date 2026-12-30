# Design: rfc6733-compliance

## Flags

- rfc6733.md Inband-Security-Id row gets Must=M.
- The decoder rejects an AVP header with Vendor bit set and Vendor-ID 0 as InvalidAvpFlagsError. A vendor-specific field cannot match a V=0 header because schema lookup uses (code,vendor). Encoding continues to derive V from the compile-time vendor.
- Existing M/P mask machinery is unchanged; source does not add 49 redundant V columns.

## PXY

- MessageSpec gains pxy from CCF tokens; generated Message alias passes the flag as a fifth bool template parameter (default false for hand-written messages).
- MessageInfo exposes proxiableAllowed. decodeMessagePayload rejects P when not allowed with InvalidHeaderFlagsError; Message::create/factory reject it. PXY-allowed messages accept both P values.

## Error answers

- Add one shared ErrorAnswerData with RFC §7.2 fields (wildcard source-only, not emitted).
- For every Request message binding generate <ShortName>ErrorAnswer (Message<ErrorAnswerData, same app-id, same code, Error>).
- Generate one extra header for ErrorAnswerData; add aliases to the existing interface message files. Users add the relevant alias to MessageRegistry like any other message type.
- Do not auto-register; registry composition remains explicit.

## Source fidelity

- Restore Proxy-Info *[AVP]; source-only marker (wildcard remains not generated as a field).
- Correct all RFC 6733 section citations in rfc6733.md and rfc6733-registry.json.
- Document that fixed order is permissive (B) and Application-ID consistency is business-layer (8), not codec validation.