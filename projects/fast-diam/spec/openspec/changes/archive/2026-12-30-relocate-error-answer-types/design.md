# Design: relocate-error-answer-types

Generated `CapabilitiesExchangeError` is emitted in `messages/.../cea.hpp` next to `CapabilitiesExchangeAnswer`; `cer.hpp` no longer defines it. The alias uses the full Answer-message name with suffix Answer replaced by Error. Pairing key is (interface, application-id, command code) and every Answer binding has a matching Request. Include of shared ErrorAnswerData moves to the Answer header. No data/MessageRegistry semantics change.
