## Why

RFC 6733 E=1 error answers are the error branch of the command Answer pair. Keeping the alias in the Request header makes users include the Request header just to get an Error type.

## What Changes

- Move error types from the Request header to the paired Answer header and use the full Answer name with `Answer` replaced by `Error`.Example: `CapabilitiesExchangeError` in `cea.hpp`.
- Keep the Request-derived name (`CerErrorAnswer` in `cea.hpp`), code/app-id and shared `ErrorAnswerData`.

## Capabilities

### Modified Capabilities
- grammar-generator