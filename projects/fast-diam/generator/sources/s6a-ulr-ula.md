# fastDiam S6a ULR/ULA grammar slice

This is the reviewed first vertical slice: the minimal ULR/ULA fields needed to exercise typed
decode, encode and routing.  The field qualifiers and message headers come from the official
3GPP CCF; unused optional fields from the full command definitions are deliberately outside
this narrow slice.  AVP definitions come from RFC 6733 and TS 29.272.

### Message Ulr
Source: 3GPP TS 29.272 V18.6.0 §7.2.3

```ccf
< Update-Location-Request > ::= < Diameter Header: 316, REQ, PXY, 16777251 >
< Session-Id >
[ Vendor-Specific-Application-Id ]
{ Auth-Session-State }
{ Origin-Host }
{ Origin-Realm }
[ Destination-Host ]
{ Destination-Realm }
{ User-Name }
{ RAT-Type }
{ ULR-Flags }
{ Visited-PLMN-Id }
[ SGSN-Number ]
*[ Proxy-Info ]
*[ Route-Record ]
```

### Message Ula
Source: 3GPP TS 29.272 V18.6.0 §7.2.4

```ccf
< Update-Location-Answer > ::= < Diameter Header: 316, PXY, 16777251 >
< Session-Id >
[ Vendor-Specific-Application-Id ]
[ Result-Code ]
[ Experimental-Result ]
{ Auth-Session-State }
{ Origin-Host }
{ Origin-Realm }
[ ULA-Flags ]
*[ Proxy-Info ]
*[ Route-Record ]
```

### AVP catalog

| Name | Code | Vendor | Type | Must | May | Should not | Must not | Source |
|---|---:|---:|---|---|---|---|---|---|
| Session-Id | 263 | 0 | UTF8String | M |  |  |  | RFC 6733 §4.2 |
| Vendor-Specific-Application-Id | 260 | 0 | Grouped | M |  |  |  | RFC 6733 §4.2 |
| Auth-Session-State | 277 | 0 | Enumerated | M |  |  |  | RFC 6733 §4.2 |
| Origin-Host | 264 | 0 | DiamIdent | M |  |  |  | RFC 6733 §4.2 |
| Origin-Realm | 296 | 0 | DiamIdent | M |  |  |  | RFC 6733 §4.2 |
| Destination-Host | 293 | 0 | DiamIdent | M |  |  |  | RFC 6733 §4.2 |
| Destination-Realm | 283 | 0 | DiamIdent | M |  |  |  | RFC 6733 §4.2 |
| User-Name | 1 | 0 | UTF8String | M |  |  |  | RFC 6733 §4.2 |
| RAT-Type | 1032 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.13 |
| ULR-Flags | 1405 | 10415 | Unsigned32 | VM |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.7 |
| Visited-PLMN-Id | 1407 | 10415 | OctetString | VM |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.9 |
| SGSN-Number | 1489 | 10415 | OctetString | VM |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.102 |
| Proxy-Info | 284 | 0 | Grouped | M |  |  |  | RFC 6733 §4.2 |
| Route-Record | 282 | 0 | DiamIdent | M |  |  |  | RFC 6733 §4.2 |
| Result-Code | 268 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §4.2 |
| Experimental-Result | 297 | 0 | Grouped | M |  |  |  | RFC 6733 §4.2 |
| ULA-Flags | 1406 | 10415 | Unsigned32 | VM |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.8 |
| Vendor-Id | 266 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §4.2 |
| Auth-Application-Id | 258 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §4.2 |
| Acct-Application-Id | 259 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §4.2 |
| Experimental-Result-Code | 298 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §4.2 |
| Proxy-Host | 280 | 0 | DiamIdent | M |  |  |  | RFC 6733 §4.2 |
| Proxy-State | 33 | 0 | OctetString | M |  |  |  | RFC 6733 §4.2 |

### Group Vendor-Specific-Application-Id
Source: RFC 6733 §4.2

```ccf
{ Vendor-Id }
[ Auth-Application-Id ]
[ Acct-Application-Id ]
```

### Group Proxy-Info
Source: RFC 6733 §4.2

```ccf
{ Proxy-Host }
{ Proxy-State }
```

### Group Experimental-Result
Source: RFC 6733 §4.2

```ccf
{ Vendor-Id }
{ Experimental-Result-Code }
```
