# fastDiam grammar generator

This directory is outside the fastDiam code repository. It contains the reviewed source
extract and the deterministic offline generator for the reviewed Diameter protocol grammars.

## Sources

`sources/*.md` are reviewed grammar inputs; `sources/rfc6733.md` covers all 49 RFC 6733 AVPs, all 14 base message types, their group closure and flags, and `sources/rfc6733-enumerations.json` is its reviewed enum catalog. TS sources and their enum catalogs use the same format. Wildcard `*[AVP]` and Failed-AVP `1*{AVP}` fields are accepted as grammar markers and validated (must be last repeated field), but are not emitted into generated Data: strict Rel-18 contracts reject unknown mandatory AVPs and ignore unknown optional ones. Fixed base messages use `ApplicationId<id>`; messages whose Application-ID comes from the carried application use `AnyApplicationId`.

`sources/*-registry.json` are reference registries (RFC 6733 and TS 29.230) used only for validation, never as grammar input for generated types.

## Run

From `projects/fast-diam/`:

```powershell
python generator/generate.py          # write fast-diam/fastdiam/...
python generator/generate.py --check  # fail on drift without writing
python generator/generate.py --check --strict-registry  # also fail on registry mismatches
python -m unittest discover -s generator -p "test_*.py"
```

The generator uses only the Python standard library; formatting the generated headers
uses the repository `clang-format` (available through the same toolchain as the project checks).
It validates source references, duplicate AVP names/code+vendor pairs, unknown references,
grouped cycles, min/max, message-key uniqueness, mutually exclusive AVP flag columns and
complete, unique enum-value entries, and complete, unique bitmask-flag catalogs (`*-flags.json`) before writing anything.

## Output

`--out` is the repository root that contains `fastdiam/` (default `fast-diam`). Generation
writes a deterministic, sorted set of headers directly at their final include-relative paths:

```text
fastdiam/avps/ietf/rfc6733.hpp              # RFC 6733 AVP vocabulary
fastdiam/messages/ietf/common/*.hpp         # Application-ID 0 message aliases
fastdiam/messages/ietf/any/*.hpp            # AnyApplicationId message aliases
fastdiam/messages/ietf/accounting/*.hpp     # Application-ID 3 (Accounting) aliases
fastdiam/avps/3gpp/ts29272.hpp              # TS 29.272 AVP vocabulary
fastdiam/messages/3gpp/s6a/*.hpp            # fastdiam::s6a message aliases
fastdiam/avps/etsi/es283034.hpp             # ETSI ES 283 034 dependency
fastdiam/messages/3gpp/{sta,swm,swx,s6b}/*.hpp # TS 29.273 message aliases
fastdiam/messages/3gpp/cx/*.hpp          # TS 29.229 Cx/Px message aliases
fastdiam/messages/3gpp/sh/*.hpp          # TS 29.329 Sh message aliases
fastdiam/messages/3gpp/s6m/*.hpp         # TS 29.336 S6m/S6n message aliases
fastdiam/messages/3gpp/s6t/*.hpp         # TS 29.336 S6t message aliases
fastdiam/messages/3gpp/s6c/*.hpp         # TS 29.338 S6c message aliases
fastdiam/messages/3gpp/sgd/*.hpp         # TS 29.338 SGd/Gdd message aliases
```

The `avps` module contains one `<source>.hpp` per source; the `messages` module contains message
headers under the interface namespace. AVP aliases use an `Avp` suffix (`SessionIdAvp`)
and live in the flat `namespace fastdiam`; enums and Grouped Data also live there without
`Enum`/`Data` suffixes (`AuthSessionState`, `SubscriptionData`). Message aliases use full command names (`fastdiam::s6a::UpdateLocationRequest`), and their payloads are `fastdiam::s6a::UpdateLocationRequestData`, both in the message header and interface namespace; the abbreviated name is only the file name (`ulr.hpp`).
Directories are file layout only. The generator does not emit a
registry alias: user code composes it. Message headers include the source TS aggregate AVP header (`fastdiam/avps/<family>/<source>.hpp`)
and `fastdiam/core/message.hpp`; the aggregate carries the direct dependencies
used by its message fields. Nested dependencies come through their own includes. Message headers do not include `decode.hpp` or `encode.hpp`.

Wildcard CCF fields (`*[AVP]`, `1*{AVP}`) are accepted as grammar markers but are not emitted into generated Data; strict Rel-18 contracts reject unknown mandatory AVPs and ignore unknown optional ones. Message bitmasks use reviewed `*-flags.json` catalogs: each listed bit generates an enumerator in an `enum class`, and the AVP value type becomes `Flags<Enum>` with get/set by named bit and raw value access.

The generated headers are committed in the code repository; do not edit them by hand.
`--check` compares all expected files and fails on missing, changed or stale generated
headers without writing on mismatch.
