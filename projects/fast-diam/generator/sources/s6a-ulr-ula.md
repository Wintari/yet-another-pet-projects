# fastDiam RFC 6733 + S6a ULR/ULA full grammar

Full named fields for TS 29.272 V18.6.0 ULR (7.2.3) and ULA (7.2.4), with transitive grouped-AVP definitions. Wildcard AVP fields are modeled explicitly as Repeated<RawAvp>.

### Message Ulr
Source: 3GPP TS 29.272 V18.6.0 §7.2.3

```ccf
< Update-Location-Request > ::= < Diameter Header: 316, REQ, PXY, 16777251 >
< Session-Id >
[ DRMP ]
[ Vendor-Specific-Application-Id ]
{ Auth-Session-State }
{ Origin-Host }
{ Origin-Realm }
[ Destination-Host ]
{ Destination-Realm }
{ User-Name }
[ OC-Supported-Features ]
*[ Supported-Features ]
[ Terminal-Information ]
{ RAT-Type }
{ ULR-Flags }
[ UE-SRVCC-Capability ]
{ Visited-PLMN-Id }
[ SGSN-Number ]
[ Homogeneous-Support-of-IMS-Voice-Over-PS-Sessions ]
[ GMLC-Address ]
*[ Active-APN ]
[ Equivalent-PLMN-List ]
[ MME-Number-for-MT-SMS ]
[ SMS-Register-Request ]
[ SGs-MME-Identity ]
[ Coupled-Node-Diameter-ID ]
[ Adjacent-PLMNs ]
[ Supported-Services ]
*[ Proxy-Info ]
*[ Route-Record ]
```

### Message Ula
Source: 3GPP TS 29.272 V18.6.0 §7.2.4

```ccf
< Update-Location-Answer > ::= < Diameter Header: 316, PXY, 16777251 >
< Session-Id >
[ DRMP ]
[ Vendor-Specific-Application-Id ]
[ Result-Code ]
[ Experimental-Result ]
[ Error-Diagnostic ]
{ Auth-Session-State }
{ Origin-Host }
{ Origin-Realm }
[ OC-Supported-Features ]
[ OC-OLR ]
*[ Load ]
*[ Supported-Features ]
[ ULA-Flags ]
[ Subscription-Data ]
*[ Reset-ID ]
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
| 3GPP-Charging-Characteristics | 13 | 10415 | UTF8String | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| 3GPP2-MEID | 1471 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| 5QI | 1713 | 10415 | Integer32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| A-MSISDN | 1643 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| AESE-Communication-Pattern | 3113 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| AMBR | 1435 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| APN-Configuration | 1430 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| APN-Configuration-Profile | 1429 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| APN-OI-Replacement | 1427 | 10415 | UTF8String | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Access-Restriction-Data | 1426 | 10415 | Unsigned32 | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Accuracy | 3137 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Active-APN | 1612 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Active-Time | 4324 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Additional-Context-Identifier | 1683 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Adjacent-Access-Restriction-Data | 1673 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Adjacent-PLMNs | 1672 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Aerial-UE-Subscription-Information | 1699 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| All-APN-Configurations-Included-Indicator | 1428 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Allocation-Retention-Priority | 1034 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Area-Scope | 1624 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Battery-Indicator | 3185 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Broadcast-Location-Assistance-Data-Types | 1700 | 10415 | Unsigned64 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| CSG-Id | 1437 | 10415 | Unsigned32 | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| CSG-Subscription-Data | 1436 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Call-Barring-Info | 1488 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Cell-Global-Identity | 1604 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Charged-Party | 857 | 10415 | UTF8String | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Client-Identity | 1480 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Collection-Period-M6-NR | 1723 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Collection-Period-M7-NR | 1724 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Collection-Period-RRM-NR | 1722 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Communication-Duration-Time | 3116 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Communication-Pattern-Set | 3114 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Complete-Data-List-Included-Indicator | 1468 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Context-Identifier | 1423 | 10415 | Unsigned32 | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Core-Network-Restrictions | 1704 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Coupled-Node-Diameter-ID | 1666 | 10415 | DiameterIdentity | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| DL-Buffering-Suggested-Packet-Count | 1674 | 10415 | Integer32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| DRMP | 301 | 0 | Enumerated |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Day-Of-Week-Mask | 563 | 0 | Unsigned32 |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1; IETF RFC 5777 §4.2.4 |
| E-UTRAN-Cell-Global-Identity | 1602 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| EPS-Subscribed-QoS-Profile | 1431 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Emergency-Info | 1687 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Equivalent-PLMN-List | 1637 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Error-Diagnostic | 1614 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Ethernet-PDN-Type-Indicator | 1707 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Event-Threshold-RSRP | 1629 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Event-Threshold-RSRQ | 1630 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Event-Threshold-SINR | 1721 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Expiration-Date | 1439 | 10415 | Time | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Ext-PDP-Address | 1621 | 10415 | Address | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Ext-PDP-Type | 1620 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Extended-Max-Requested-BW-DL | 554 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Extended-Max-Requested-BW-UL | 555 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| External-Client | 1479 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| External-Identifier | 3111 | 10415 | UTF8String | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Feature-List | 630 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Feature-List-ID | 629 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| GMLC-Address | 2405 | 10415 | Address | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| GMLC-Number | 1474 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| GMLC-Restriction | 1481 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| GPRS-Subscription-Data | 1467 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Group-PLMN-Id | 1677 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Group-Service-Id | 1676 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Guaranteed-Flow-Bitrates | 1715 | 10415 | Integer32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| HPLMN-ODB | 1418 | 10415 | Unsigned32 | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Homogeneous-Support-of-IMS-Voice-Over-PS-Sessions | 1493 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| IAB-Operation-Permission | 1709 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| ICS-Indicator | 1491 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| IMEI | 1402 | 10415 | UTF8String | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| IMSI-Group-Id | 1675 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Interworking-5GS-Indicator | 1706 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Job-Type | 1623 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| LCS-Info | 1473 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| LCS-PrivacyException | 1475 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| LIPA-Permission | 1618 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| List-Of-Measurements | 1625 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Load | 650 | 0 | Grouped |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Load-Type | 651 | 0 | Enumerated |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Load-Value | 652 | 0 | Unsigned64 |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Local-Group-Id | 1678 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Location-Area-Identity | 1606 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Location-Information-Configuration | 3135 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Logging-Duration | 1632 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Logging-Interval | 1631 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MDT-Allowed-PLMN-Id | 1671 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MDT-Configuration | 1622 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MDT-Configuration-NR | 1720 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MDT-User-Consent | 1634 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MIP-Home-Agent-Address | 334 | 0 | Address |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MIP-Home-Agent-Host | 348 | 0 | Grouped |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MIP6-Agent-Info | 486 | 0 | Grouped |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MIP6-Home-Link-Prefix | 125 | 0 | OctetString |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MME-Number-for-MT-SMS | 1645 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MO-LR | 1485 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MONTE-Location-Type | 3136 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MPS-Priority | 1616 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MSISDN | 701 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MTC-Provider-ID | 3179 | 10415 | UTF8String | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| MTC-Provider-Info | 3178 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Max-Requested-Bandwidth-DL | 515 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Max-Requested-Bandwidth-UL | 516 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Maximum-Flow-Bitrates | 1716 | 10415 | Integer32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Maximum-Number-of-Reports | 3128 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Maximum-Response-Time | 3134 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Measurement-Period-LTE | 1655 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Measurement-Period-UMTS | 1656 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Monitoring-Duration | 3130 | 10415 | Time | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Monitoring-Event-Configuration | 3122 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Monitoring-Type | 3127 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| NR-Cell-Global-Identity | 1726 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Network-Access-Mode | 1417 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Non-IP-Data-Delivery-Mechanism | 1682 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Non-IP-PDN-Type-Indicator | 1681 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Notification-To-UE-User | 1478 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| OC-Feature-Vector | 622 | 0 | Unsigned64 |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| OC-OLR | 623 | 0 | Grouped |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| OC-Reduction-Percentage | 627 | 0 | Unsigned32 |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| OC-Report-Type | 626 | 0 | Enumerated |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| OC-Sequence-Number | 624 | 0 | Unsigned64 |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| OC-Supported-Features | 621 | 0 | Grouped |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| OC-Validity-Duration | 625 | 0 | Unsigned32 |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| OMC-Id | 1466 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Operation-Mode | 1702 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Operator-Determined-Barring | 1425 | 10415 | Unsigned32 | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PC5-Flow-Bitrates | 1714 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PC5-Link-AMBR | 1718 | 10415 | Integer32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PC5-QoS-Flow | 1712 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PC5-Range | 1717 | 10415 | Integer32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PDN-Connection-Continuity | 1690 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PDN-Connectivity-Status-Configuration | 3180 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PDN-GW-Allocation-Type | 1438 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PDN-Type | 1456 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PDP-Address | 1227 | 10415 | Address | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PDP-Context | 1469 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PDP-Type | 1470 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| PLMN-Client | 1482 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Paging-Time-Window | 1701 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Paging-Time-Window-Length | 1703 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Periodic-Communication-Indicator | 3115 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Periodic-Time | 3117 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Positioning-Method | 1659 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Pre-emption-Capability | 1047 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Pre-emption-Vulnerability | 1048 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Preferred-Data-Mode | 1686 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Priority-Level | 1046 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| ProSe-Permission | 3702 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| ProSe-Subscription-Data | 3701 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| QoS-Class-Identifier | 1028 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| QoS-Subscribed | 1404 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| RAT-Frequency-Selection-Priority-ID | 1440 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| RDS-Indicator | 1697 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Reachability-Type | 3132 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Reference-ID-Validity-Time | 3148 | 10415 | Time | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Regional-Subscription-Zone-Code | 1446 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Relay-Node-Indicator | 1633 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Report-Amount | 1628 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Report-Interval | 1627 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Reporting-Trigger | 1626 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Reset-ID | 1670 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Restoration-Priority | 1663 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Roaming-Restricted-Due-To-Unsupported-Feature | 1457 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Routing-Area-Identity | 1605 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SCEF-ID | 3125 | 10415 | DiameterIdentity | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SCEF-Realm | 1684 | 10415 | DiameterIdentity | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SCEF-Reference-ID | 3124 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SCEF-Reference-ID-Ext | 3186 | 10415 | Unsigned64 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SCEF-Reference-ID-for-Deletion | 3126 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SCEF-Reference-ID-for-Deletion-Ext | 3187 | 10415 | Unsigned64 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SGs-MME-Identity | 1664 | 10415 | UTF8String | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SIPTO-Local-Network-Permission | 1665 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SIPTO-Permission | 1613 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SMS-Register-Request | 1648 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SS-Code | 1476 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SS-Status | 1477 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| STN-SR | 1433 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Scheduled-Communication-Time | 3118 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Sensor-Measurement | 1725 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Served-Party-IP-Address | 848 | 10415 | Address | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Service-Gap-Time | 1698 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Service-Selection | 493 | 0 | UTF8String |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Service-Type | 1483 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| ServiceTypeIdentity | 1484 | 10415 | Unsigned32 | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Software-Version | 1403 | 10415 | UTF8String | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| SourceID | 649 | 0 | DiameterIdentity |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Specific-APN-Info | 1472 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Stationary-Indication | 3119 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Subscribed-ARPI | 1708 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Subscribed-Periodic-RAU-TAU-Timer | 1619 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Subscribed-VSRVCC | 1636 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Subscriber-Status | 1424 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Subscription-Data | 1400 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Subscription-Data-Flags | 1654 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Supported-Features | 628 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Supported-Monitoring-Events | 3144 | 10415 | Unsigned64 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Supported-Services | 3143 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| TS-Code | 1487 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Teleservice-List | 1486 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Terminal-Information | 1401 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Third-Context-Identifier | 1719 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Time-Of-Day-End | 562 | 0 | Unsigned32 |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Time-Of-Day-Start | 561 | 0 | Unsigned32 |  | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Trace-Collection-Entity | 1452 | 10415 | Address | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Trace-Data | 1458 | 10415 | Grouped | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Trace-Depth | 1462 | 10415 | Enumerated | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Trace-Event-List | 1465 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Trace-Interface-List | 1464 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Trace-NE-Type-List | 1463 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Trace-Reference | 1459 | 10415 | OctetString | M, V |  |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Trace-Reporting-Consumer-Uri | 1727 | 10415 | DiameterURI | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Tracking-Area-Identity | 1603 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Traffic-Profile | 3183 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| UE-PC5-AMBR | 1693 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| UE-PC5-QoS | 1711 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| UE-Reachability-Configuration | 3129 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| UE-SRVCC-Capability | 1615 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| UE-Usage-Type | 1680 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| V2X-Permission | 1689 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| V2X-Subscription-Data | 1688 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| V2X-Subscription-Data-Nr | 1710 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| VPLMN-Dynamic-Address-Allowed | 1432 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| VPLMN-LIPA-Allowed | 1617 | 10415 | Enumerated | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Visited-Network-Identifier | 600 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| WLAN-offloadability | 1667 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| WLAN-offloadability-EUTRAN | 1668 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| WLAN-offloadability-UTRAN | 1669 | 10415 | Unsigned32 | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| eDRX-Cycle-Length | 1691 | 10415 | Grouped | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| eDRX-Cycle-Length-Value | 1692 | 10415 | OctetString | V | M |  |  | 3GPP TS 29.272 V18.6.0 §7.3.1 |
| Firmware-Revision | 267 | 0 | Unsigned32 |  |  |  | M | RFC 6733 §5.3.4 |
| Host-IP-Address | 257 | 0 | Address | M |  |  |  | RFC 6733 §5.3.5 |
| Supported-Vendor-Id | 265 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §5.3.6 |
| Product-Name | 269 | 0 | UTF8String |  |  |  | M | RFC 6733 §5.3.7 |
| Disconnect-Cause | 273 | 0 | Enumerated | M |  |  |  | RFC 6733 §5.4.3 |
| Inband-Security-Id | 299 | 0 | Unsigned32 |  |  |  |  | RFC 6733 §6.10 |
| Redirect-Host | 292 | 0 | DiameterURI | M |  |  |  | RFC 6733 §6.12 |
| Redirect-Host-Usage | 261 | 0 | Enumerated | M |  |  |  | RFC 6733 §6.13 |
| Redirect-Max-Cache-Time | 262 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §6.14 |
| Error-Message | 281 | 0 | UTF8String |  |  |  | M | RFC 6733 §7.3 |
| Error-Reporting-Host | 294 | 0 | DiameterIdentity |  |  |  | M | RFC 6733 §7.4 |
| Failed-AVP | 279 | 0 | Grouped | M |  |  |  | RFC 6733 §7.5 |
| Auth-Request-Type | 274 | 0 | Enumerated | M |  |  |  | RFC 6733 §8.7 |
| Authorization-Lifetime | 291 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §8.9 |
| Auth-Grace-Period | 276 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §8.10 |
| Re-Auth-Request-Type | 285 | 0 | Enumerated | M |  |  |  | RFC 6733 §8.12 |
| Session-Timeout | 27 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §8.13 |
| Termination-Cause | 295 | 0 | Enumerated | M |  |  |  | RFC 6733 §8.15 |
| Origin-State-Id | 278 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §8.16 |
| Session-Binding | 270 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §8.17 |
| Session-Server-Failover | 271 | 0 | Enumerated | M |  |  |  | RFC 6733 §8.18 |
| Multi-Round-Time-Out | 272 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §8.19 |
| Class | 25 | 0 | OctetString | M |  |  |  | RFC 6733 §8.20 |
| Event-Timestamp | 55 | 0 | Time | M |  |  |  | RFC 6733 §8.21 |
| Accounting-Record-Type | 480 | 0 | Enumerated | M |  |  |  | RFC 6733 §9.8.1 |
| Acct-Interim-Interval | 85 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §9.8.2 |
| Accounting-Record-Number | 485 | 0 | Unsigned32 | M |  |  |  | RFC 6733 §9.8.3 |
| Acct-Session-Id | 44 | 0 | OctetString | M |  |  |  | RFC 6733 §9.8.4 |
| Acct-Multi-Session-Id | 50 | 0 | UTF8String | M |  |  |  | RFC 6733 §9.8.5 |
| Accounting-Sub-Session-Id | 287 | 0 | Unsigned64 | M |  |  |  | RFC 6733 §9.8.6 |
| Accounting-Realtime-Required | 483 | 0 | Enumerated | M |  |  |  | RFC 6733 §9.8.7 |

### Group AESE-Communication-Pattern
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ SCEF-Reference-ID ]
[ SCEF-Reference-ID-Ext ]
{ SCEF-ID }
*[ SCEF-Reference-ID-for-Deletion ]
*[ SCEF-Reference-ID-for-Deletion-Ext ]
*[ Communication-Pattern-Set ]
[ MTC-Provider-Info ]
```

### Group AMBR
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Max-Requested-Bandwidth-UL }
{ Max-Requested-Bandwidth-DL }
[ Extended-Max-Requested-BW-UL ]
[ Extended-Max-Requested-BW-DL ]
```

### Group APN-Configuration
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Context-Identifier }
0*2[ Served-Party-IP-Address ]
{ PDN-Type }
{ Service-Selection }
[ EPS-Subscribed-QoS-Profile ]
[ VPLMN-Dynamic-Address-Allowed ]
[ MIP6-Agent-Info ]
[ Visited-Network-Identifier ]
[ PDN-GW-Allocation-Type ]
[ 3GPP-Charging-Characteristics ]
[ AMBR ]
*[ Specific-APN-Info ]
[ APN-OI-Replacement ]
[ SIPTO-Permission ]
[ LIPA-Permission ]
[ Restoration-Priority ]
[ SIPTO-Local-Network-Permission ]
[ WLAN-offloadability ]
[ Non-IP-PDN-Type-Indicator ]
[ Non-IP-Data-Delivery-Mechanism ]
[ SCEF-ID ]
[ SCEF-Realm ]
[ Preferred-Data-Mode ]
[ PDN-Connection-Continuity ]
[ RDS-Indicator ]
[ Interworking-5GS-Indicator ]
[ Ethernet-PDN-Type-Indicator ]
```

### Group APN-Configuration-Profile
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Context-Identifier }
[ Additional-Context-Identifier ]
[ Third-Context-Identifier ]
{ All-APN-Configurations-Included-Indicator }
1*{ APN-Configuration }
```

### Group Active-APN
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Context-Identifier }
[ Service-Selection ]
[ MIP6-Agent-Info ]
[ Visited-Network-Identifier ]
*[ Specific-APN-Info ]
```

### Group Adjacent-Access-Restriction-Data
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Visited-PLMN-Id }
{ Access-Restriction-Data }
```

### Group Adjacent-PLMNs
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
1*{ Visited-PLMN-Id }
```

### Group Allocation-Retention-Priority
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Priority-Level }
[ Pre-emption-Capability ]
[ Pre-emption-Vulnerability ]
```

### Group Area-Scope
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
*[ Cell-Global-Identity ]
*[ E-UTRAN-Cell-Global-Identity ]
*[ Routing-Area-Identity ]
*[ Location-Area-Identity ]
*[ Tracking-Area-Identity ]
*[ NR-Cell-Global-Identity ]
```

### Group CSG-Subscription-Data
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ CSG-Id }
[ Expiration-Date ]
*[ Service-Selection ]
[ Visited-PLMN-Id ]
```

### Group Call-Barring-Info
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ SS-Code }
{ SS-Status }
```

### Group Communication-Pattern-Set
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ Periodic-Communication-Indicator ]
[ Communication-Duration-Time ]
[ Periodic-Time ]
*[ Scheduled-Communication-Time ]
[ Stationary-Indication ]
[ Reference-ID-Validity-Time ]
[ Traffic-Profile ]
[ Battery-Indicator ]
```

### Group EPS-Subscribed-QoS-Profile
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ QoS-Class-Identifier }
{ Allocation-Retention-Priority }
```

### Group Emergency-Info
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ MIP6-Agent-Info ]
```

### Group Equivalent-PLMN-List
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
1*{ Visited-PLMN-Id }
```

### Group Experimental-Result
Source: RFC 6733 §4.2

```ccf
{ Vendor-Id }
{ Experimental-Result-Code }
```

### Group External-Client
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Client-Identity }
[ GMLC-Restriction ]
[ Notification-To-UE-User ]
```

### Group GPRS-Subscription-Data
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Complete-Data-List-Included-Indicator }
1*50{ PDP-Context }
```

### Group IMSI-Group-Id
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Group-Service-Id }
{ Group-PLMN-Id }
{ Local-Group-Id }
```

### Group LCS-Info
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
*[ GMLC-Number ]
*[ LCS-PrivacyException ]
*[ MO-LR ]
```

### Group LCS-PrivacyException
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ SS-Code }
{ SS-Status }
[ Notification-To-UE-User ]
*[ External-Client ]
*[ PLMN-Client ]
*[ Service-Type ]
```

### Group Load
Source: RFC 8583 §7.1

```ccf
[ Load-Type ]
[ Load-Value ]
[ SourceID ]
```

### Group Location-Information-Configuration
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ MONTE-Location-Type ]
[ Accuracy ]
[ Periodic-Time ]
```

### Group MDT-Configuration
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Job-Type }
[ Area-Scope ]
[ List-Of-Measurements ]
[ Reporting-Trigger ]
[ Report-Interval ]
[ Report-Amount ]
[ Event-Threshold-RSRP ]
[ Event-Threshold-RSRQ ]
[ Logging-Interval ]
[ Logging-Duration ]
[ Measurement-Period-LTE ]
[ Measurement-Period-UMTS ]
```

### Group MDT-Configuration-NR
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Job-Type }
[ Area-Scope ]
[ List-Of-Measurements ]
[ Reporting-Trigger ]
[ Report-Interval ]
[ Report-Amount ]
[ Event-Threshold-RSRP ]
[ Event-Threshold-RSRQ ]
[ Event-Threshold-SINR ]
[ Collection-Period-RRM-NR ]
[ Collection-Period-M6-NR ]
[ Collection-Period-M7-NR ]
[ Positioning-Method ]
*[ Sensor-Measurement ]
*[ MDT-Allowed-PLMN-Id ]
```

### Group MIP-Home-Agent-Host
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ Destination-Realm ]
[ Destination-Host ]
```

### Group MIP6-Agent-Info
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ MIP-Home-Agent-Address ]
[ MIP-Home-Agent-Host ]
[ MIP6-Home-Link-Prefix ]
```

### Group MO-LR
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ SS-Code }
{ SS-Status }
```

### Group MTC-Provider-Info
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ MTC-Provider-ID ]
```

### Group Monitoring-Event-Configuration
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ SCEF-Reference-ID ]
[ SCEF-Reference-ID-Ext ]
{ SCEF-ID }
{ Monitoring-Type }
*[ SCEF-Reference-ID-for-Deletion ]
*[ SCEF-Reference-ID-for-Deletion-Ext ]
[ Maximum-Number-of-Reports ]
[ Monitoring-Duration ]
[ Charged-Party ]
[ UE-Reachability-Configuration ]
[ Location-Information-Configuration ]
[ SCEF-Realm ]
[ External-Identifier ]
[ MTC-Provider-Info ]
[ PDN-Connectivity-Status-Configuration ]
```

### Group OC-OLR
Source: RFC 7683 §7.1

```ccf
{ OC-Sequence-Number }
{ OC-Report-Type }
[ OC-Reduction-Percentage ]
[ OC-Validity-Duration ]
```

### Group OC-Supported-Features
Source: RFC 7683 §7.1

```ccf
[ OC-Feature-Vector ]
```

### Group PC5-Flow-Bitrates
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ Guaranteed-Flow-Bitrates ]
[ Maximum-Flow-Bitrates ]
```

### Group PC5-QoS-Flow
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ 5QI }
[ PC5-Flow-Bitrates ]
[ PC5-Range ]
```

### Group PDN-Connectivity-Status-Configuration
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ Service-Selection ]
```

### Group PDP-Context
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Context-Identifier }
{ PDP-Type }
[ PDP-Address ]
{ QoS-Subscribed }
[ VPLMN-Dynamic-Address-Allowed ]
{ Service-Selection }
[ 3GPP-Charging-Characteristics ]
[ Ext-PDP-Type ]
[ Ext-PDP-Address ]
[ AMBR ]
[ APN-OI-Replacement ]
[ SIPTO-Permission ]
[ LIPA-Permission ]
[ Restoration-Priority ]
[ SIPTO-Local-Network-Permission ]
[ Non-IP-Data-Delivery-Mechanism ]
[ SCEF-ID ]
```

### Group Paging-Time-Window
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Operation-Mode }
{ Paging-Time-Window-Length }
```

### Group ProSe-Subscription-Data
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ ProSe-Permission }
```

### Group Proxy-Info
Source: RFC 6733 §4.2

```ccf
{ Proxy-Host }
{ Proxy-State }
```

### Group Scheduled-Communication-Time
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ Day-Of-Week-Mask ]
[ Time-Of-Day-Start ]
[ Time-Of-Day-End ]
```

### Group Service-Type
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ ServiceTypeIdentity }
[ GMLC-Restriction ]
[ Notification-To-UE-User ]
```

### Group Specific-APN-Info
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Service-Selection }
{ MIP6-Agent-Info }
[ Visited-Network-Identifier ]
```

### Group Subscription-Data
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ Subscriber-Status ]
[ MSISDN ]
[ A-MSISDN ]
[ STN-SR ]
[ ICS-Indicator ]
[ Network-Access-Mode ]
[ Operator-Determined-Barring ]
[ HPLMN-ODB ]
0*10[ Regional-Subscription-Zone-Code ]
[ Access-Restriction-Data ]
[ APN-OI-Replacement ]
[ LCS-Info ]
[ Teleservice-List ]
*[ Call-Barring-Info ]
[ 3GPP-Charging-Characteristics ]
[ AMBR ]
[ APN-Configuration-Profile ]
[ RAT-Frequency-Selection-Priority-ID ]
[ Trace-Data ]
[ GPRS-Subscription-Data ]
*[ CSG-Subscription-Data ]
[ Roaming-Restricted-Due-To-Unsupported-Feature ]
[ Subscribed-Periodic-RAU-TAU-Timer ]
[ MPS-Priority ]
[ VPLMN-LIPA-Allowed ]
[ Relay-Node-Indicator ]
[ MDT-User-Consent ]
[ Subscribed-VSRVCC ]
[ ProSe-Subscription-Data ]
[ Subscription-Data-Flags ]
*[ Adjacent-Access-Restriction-Data ]
[ DL-Buffering-Suggested-Packet-Count ]
*[ IMSI-Group-Id ]
[ UE-Usage-Type ]
*[ AESE-Communication-Pattern ]
*[ Monitoring-Event-Configuration ]
[ Emergency-Info ]
[ V2X-Subscription-Data ]
[ V2X-Subscription-Data-Nr ]
*[ eDRX-Cycle-Length ]
[ External-Identifier ]
[ Active-Time ]
[ Service-Gap-Time ]
[ Broadcast-Location-Assistance-Data-Types ]
[ Aerial-UE-Subscription-Information ]
[ Core-Network-Restrictions ]
*[ Paging-Time-Window ]
[ Subscribed-ARPI ]
[ IAB-Operation-Permission ]
```

### Group Supported-Features
Source: 3GPP TS 29.229 V18.6.0 §5.1.6

```ccf
{ Vendor-Id }
{ Feature-List-ID }
{ Feature-List }
```

### Group Supported-Services
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ Supported-Monitoring-Events ]
```

### Group Teleservice-List
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
1*{ TS-Code }
```

### Group Terminal-Information
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ IMEI ]
[ 3GPP2-MEID ]
[ Software-Version ]
```

### Group Trace-Data
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ Trace-Reference }
{ Trace-Depth }
{ Trace-NE-Type-List }
[ Trace-Interface-List ]
{ Trace-Event-List }
[ OMC-Id ]
{ Trace-Collection-Entity }
[ MDT-Configuration ]
[ MDT-Configuration-NR ]
[ Trace-Reporting-Consumer-Uri ]
```

### Group UE-PC5-QoS
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
1*{ PC5-QoS-Flow }
[ PC5-Link-AMBR ]
```

### Group UE-Reachability-Configuration
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ Reachability-Type ]
[ Maximum-Response-Time ]
```

### Group V2X-Subscription-Data
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ V2X-Permission ]
[ UE-PC5-AMBR ]
```

### Group V2X-Subscription-Data-Nr
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ V2X-Permission ]
[ UE-PC5-AMBR ]
[ UE-PC5-QoS ]
```

### Group Vendor-Specific-Application-Id
Source: RFC 6733 §4.2

```ccf
{ Vendor-Id }
[ Auth-Application-Id ]
[ Acct-Application-Id ]
```

### Group WLAN-offloadability
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
[ WLAN-offloadability-EUTRAN ]
[ WLAN-offloadability-UTRAN ]
```

### Group eDRX-Cycle-Length
Source: 3GPP TS 29.272 V18.6.0 §7.3.1

```ccf
{ RAT-Type }
{ eDRX-Cycle-Length-Value }
```



### Group Failed-AVP
Source: RFC 6733 §7.5

```ccf
1* { AVP }
```

### Message Cer
Source: RFC 6733 §5.3.1
Application-Id: 0

```ccf
<CER> ::= < Diameter Header: 257, REQ >
{ Origin-Host }
{ Origin-Realm }
1* { Host-IP-Address }
{ Vendor-Id }
{ Product-Name }
[ Origin-State-Id ]
* [ Supported-Vendor-Id ]
* [ Auth-Application-Id ]
* [ Inband-Security-Id ]
* [ Acct-Application-Id ]
* [ Vendor-Specific-Application-Id ]
[ Firmware-Revision ]
* [ AVP ]
```

### Message Cea
Source: RFC 6733 §5.3.2
Application-Id: 0

```ccf
<CEA> ::= < Diameter Header: 257 >
{ Result-Code }
{ Origin-Host }
{ Origin-Realm }
1* { Host-IP-Address }
{ Vendor-Id }
{ Product-Name }
[ Origin-State-Id ]
[ Error-Message ]
[ Failed-AVP ]
* [ Supported-Vendor-Id ]
* [ Auth-Application-Id ]
* [ Inband-Security-Id ]
* [ Acct-Application-Id ]
* [ Vendor-Specific-Application-Id ]
[ Firmware-Revision ]
* [ AVP ]
```

### Message Dpr
Source: RFC 6733 §5.4.1
Application-Id: 0

```ccf
<DPR>  ::= < Diameter Header: 282, REQ >
{ Origin-Host }
{ Origin-Realm }
{ Disconnect-Cause }
* [ AVP ]
```

### Message Dpa
Source: RFC 6733 §5.4.2
Application-Id: 0

```ccf
<DPA>  ::= < Diameter Header: 282 >
{ Result-Code }
{ Origin-Host }
{ Origin-Realm }
[ Error-Message ]
[ Failed-AVP ]
* [ AVP ]
```

### Message Dwr
Source: RFC 6733 §5.5.1
Application-Id: 0

```ccf
<DWR>  ::= < Diameter Header: 280, REQ >
{ Origin-Host }
{ Origin-Realm }
[ Origin-State-Id ]
* [ AVP ]
```

### Message Dwa
Source: RFC 6733 §5.5.2
Application-Id: 0

```ccf
<DWA>  ::= < Diameter Header: 280 >
{ Result-Code }
{ Origin-Host }
{ Origin-Realm }
[ Error-Message ]
[ Failed-AVP ]
[ Origin-State-Id ]
* [ AVP ]
```

### Message Rar
Source: RFC 6733 §8.3.1
Application-Id: any

```ccf
<RAR>  ::= < Diameter Header: 258, REQ, PXY >
< Session-Id >
{ Origin-Host }
{ Origin-Realm }
{ Destination-Realm }
{ Destination-Host }
{ Auth-Application-Id }
{ Re-Auth-Request-Type }
[ User-Name ]
[ Origin-State-Id ]
* [ Proxy-Info ]
* [ Route-Record ]
* [ AVP ]
```

### Message Raa
Source: RFC 6733 §8.3.2
Application-Id: any

```ccf
<RAA>  ::= < Diameter Header: 258, PXY >
< Session-Id >
{ Result-Code }
{ Origin-Host }
{ Origin-Realm }
[ User-Name ]
[ Origin-State-Id ]
[ Error-Message ]
[ Error-Reporting-Host ]
[ Failed-AVP ]
* [ Redirect-Host ]
[ Redirect-Host-Usage ]
[ Redirect-Max-Cache-Time ]
* [ Proxy-Info ]
* [ AVP ]
```

### Message Str
Source: RFC 6733 §8.4.1
Application-Id: any

```ccf
<STR>  ::= < Diameter Header: 275, REQ, PXY >
< Session-Id >
{ Origin-Host }
{ Origin-Realm }
{ Destination-Realm }
{ Auth-Application-Id }
{ Termination-Cause }
[ User-Name ]
[ Destination-Host ]
* [ Class ]
[ Origin-State-Id ]
* [ Proxy-Info ]
* [ Route-Record ]
* [ AVP ]
```

### Message Sta
Source: RFC 6733 §8.4.2
Application-Id: any

```ccf
<STA> ::= < Diameter Header: 275, PXY >
< Session-Id >
{ Result-Code }
{ Origin-Host }
{ Origin-Realm }
[ User-Name ]
* [ Class ]
[ Error-Message ]
[ Error-Reporting-Host ]
[ Failed-AVP ]
[ Origin-State-Id ]
* [ Redirect-Host ]
[ Redirect-Host-Usage ]
[ Redirect-Max-Cache-Time ]
* [ Proxy-Info ]
* [ AVP ]
```

### Message Asr
Source: RFC 6733 §8.5.1
Application-Id: any

```ccf
<ASR>  ::= < Diameter Header: 274, REQ, PXY >
< Session-Id >
{ Origin-Host }
{ Origin-Realm }
{ Destination-Realm }
{ Destination-Host }
{ Auth-Application-Id }
[ User-Name ]
[ Origin-State-Id ]
* [ Proxy-Info ]
* [ Route-Record ]
* [ AVP ]
```

### Message Asa
Source: RFC 6733 §8.5.2
Application-Id: any

```ccf
<ASA>  ::= < Diameter Header: 274, PXY >
< Session-Id >
{ Result-Code }
{ Origin-Host }
{ Origin-Realm }
[ User-Name ]
[ Origin-State-Id ]
[ Error-Message ]
[ Error-Reporting-Host ]
[ Failed-AVP ]
* [ Redirect-Host ]
[ Redirect-Host-Usage ]
[ Redirect-Max-Cache-Time ]
* [ Proxy-Info ]
* [ AVP ]
```

### Message Acr
Source: RFC 6733 §9.7.1
Application-Id: any

```ccf
<ACR> ::= < Diameter Header: 271, REQ, PXY >
< Session-Id >
{ Origin-Host }
{ Origin-Realm }
{ Destination-Realm }
{ Accounting-Record-Type }
{ Accounting-Record-Number }
[ Acct-Application-Id ]
[ Vendor-Specific-Application-Id ]
[ User-Name ]
[ Destination-Host ]
[ Accounting-Sub-Session-Id ]
[ Acct-Session-Id ]
[ Acct-Multi-Session-Id ]
[ Acct-Interim-Interval ]
[ Accounting-Realtime-Required ]
[ Origin-State-Id ]
[ Event-Timestamp ]
* [ Proxy-Info ]
* [ Route-Record ]
* [ AVP ]
```

### Message Aca
Source: RFC 6733 §9.7.2
Application-Id: any

```ccf
<ACA> ::= < Diameter Header: 271, PXY >
< Session-Id >
{ Result-Code }
{ Origin-Host }
{ Origin-Realm }
{ Accounting-Record-Type }
{ Accounting-Record-Number }
[ Acct-Application-Id ]
[ Vendor-Specific-Application-Id ]
[ User-Name ]
[ Accounting-Sub-Session-Id ]
[ Acct-Session-Id ]
[ Acct-Multi-Session-Id ]
[ Error-Message ]
[ Error-Reporting-Host ]
[ Failed-AVP ]
[ Acct-Interim-Interval ]
[ Accounting-Realtime-Required ]
[ Origin-State-Id ]
[ Event-Timestamp ]
* [ Proxy-Info ]
* [ AVP ]
```
