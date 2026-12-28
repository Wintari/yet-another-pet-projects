# Design: add-diameter-code-registries

## Registry shape

JSON schema 1: `specification`, `title`, `version`, `vendorId`, arrays `applicationIds`, `commandCodes`, `avpCodes` (`code`, `name`, `dataType`, `vendor`), and result codes (`resultCodes` or `experimentalResultCodes`). Registry files are input data only.

## Validation

`registry_issues(grammar, registries)` builds an index by `(vendor, code)` and sets of Application-IDs / command codes. For each grammar AVP it reports missing code or name/dataType mismatch; for each message it reports unknown Application-ID/command code. Default: warnings to stderr; with `--strict-registry`: `GrammarError` before writing. Absence is a warning because registries may be incomplete; extra registry entries are allowed.

## Loading and source split

Default inputs are sorted globs: all `sources/*.md`, `*-enumerations.json`, `*-registry.json`. `--source` and `--enumerations` remain repeatable overrides. `combine_grammars` merges all parsed grammars; structural duplicate checks remain global.

## Phase 0 boundary

Only RFC 6733 grammar/enums plus both registries remain. TS 29.272, RFC 5777/7683/8583 dependencies, TS 29.229 dependency and their generated headers/enums were removed from Phase 0. RFC 6733 registry verification: 49 AVP, 7 command codes, 3 Application-IDs, 33 result codes; zero issues. `APN-Id` type is fixed to OctetString with TS 29.234 §10.1.15 as supporting source.
