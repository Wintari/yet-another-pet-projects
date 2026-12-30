## ADDED Requirements

### Requirement: Message PXY metadata

`Message` SHALL accept a fifth bool template parameter (default false) exposed as `MessageInfo<MessageT>::proxiableAllowed`. A generated message SHALL pass true exactly when its CCF contains PXY. Decoding a header with P=1 for a message where proxiableAllowed is false SHALL fail with InvalidHeaderFlagsError; Message::create/factory SHALL refuse proxiable=true in that case. PXY-allowed messages accept both P values.

#### Scenario: PXY allows P bit
- **WHEN** a generated Request has PXY in its CCF and is created with proxiable=true
- **THEN** header P is set and decode succeeds

#### Scenario: P is rejected where CCF has no PXY
- **WHEN** a wire message with P=1 is decoded as a message whose CCF has no PXY
- **THEN** decode returns InvalidHeaderFlagsError

#### Scenario: Factory refuses unsupported proxiable
- **WHEN** Message::create is called with proxiable=true for a message without PXY
- **THEN** it returns an empty MessagePtr

### Requirement: Vendor flag validation

Для известного AVP заголовок с V=1 и Vendor-ID 0 SHALL отклоняться с InvalidAvpFlagsError. Письменный V-бит SHALL выводиться encoder-ом из compile-time vendor; соответствующий vendor-specific AVP SHALL кодироваться с V=1. AVP с V=0 может соответствовать только vendor 0.

#### Scenario: Vendor bit without vendor id rejected
- **WHEN** a known vendor-0 AVP has V=1 and Vendor-ID 0
- **THEN** decode returns InvalidAvpFlagsError

#### Scenario: Vendor AVP emitted with V
- **WHEN** a vendor-specific Avp is encoded
- **THEN** V is set and Vendor-ID is written