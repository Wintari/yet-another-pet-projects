# fastDiam grammar generator

This directory is outside the fastDiam code repository. It contains the reviewed source
extract and the deterministic offline generator for the reviewed Diameter protocol grammars.

## Sources

`sources/*.md` are reviewed grammar inputs; `sources/rfc6733.md` covers all 49 RFC 6733 AVPs, all 14 base message types, their group closure and flags, and `sources/rfc6733-enumerations.json` is its reviewed enum catalog. TS sources and their enum catalogs use the same format. Wildcard `*[AVP]` and `1*{AVP}` fields are accepted as grammar markers and validated (must be last repeated field), but are not emitted into generated Data: strict Release-19 contracts reject unknown mandatory AVPs and ignore unknown optional ones. Two wildcard-only Group definitions (`Failed-AVP`, `QoS-Parameters`) are modeled as raw `OctetString` payloads (a `.view()` span of original-AVP bytes) rather than Grouped Data. Fixed base messages use `ApplicationId<id>`; messages whose Application-ID comes from the carried application use `AnyApplicationId`.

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
fastdiam/dictionary/avps/common.hpp                  # base (shared across families)
fastdiam/dictionary/avps/3gpp/common.hpp             # 3GPP domain common
fastdiam/dictionary/avps/3gpp/s6a/common.hpp         # application common
fastdiam/dictionary/avps/3gpp/s6a/ulr.hpp            # per-message AVP header / composer
fastdiam/dictionary/messages/3gpp/s6a/ulr.hpp       # thin message Data + alias header
```

AVP headers are grouped by usage, not by TS source. The generator walks every message binding
transitively through Grouped fields and assigns each AVP to exactly one layer: one message
header -> `avps/<family>/<interface>/<message>.hpp`; multiple messages of one interface ->
`avps/<family>/<interface>/common.hpp`; multiple interfaces of one family -> `avps/<family>/common.hpp`;
multiple families -> `avps/common.hpp` (base). AVPs outside any message are reported as a generator warning and are not generated. Source TS
remains provenance metadata only.

A per-message AVP header is generated for every message header, even when the message has no
local AVPs: it then only composes the app-common header without a namespace block or core/standard includes.
its per-message AVP header to app common to domain common to base common. A message header is thin: it
defines only message Data and the message alias, and includes `fastdiam/codec/message.hpp` plus
its per-message AVP header.

AVP aliases use an `Avp` suffix (`SessionIdAvp`) and live in the flat `namespace fastdiam`;
enums and Grouped Data also live there without `Enum`/`Data` suffixes (`AuthSessionState`,
`SubscriptionData`). Message aliases use full command names (`fastdiam::s6a::UpdateLocationRequest`),
and their payloads are `fastdiam::s6a::UpdateLocationRequestData` in the message header and
interface namespace; the abbreviated name is only the file name (`ulr.hpp`).

Wildcard CCF fields (`*[AVP]`, `1*{AVP}`) are accepted as grammar markers but are not emitted into
generated Data; strict Rel-18 contracts reject unknown mandatory AVPs and ignore unknown optional
ones. The wildcard-only `Failed-AVP` and `QoS-Parameters` groups are emitted as raw `OctetString`
AVP values instead of Grouped Data. Message bitmasks use reviewed `*-flags.json` catalogs: each listed bit generates an
enumerator in an `enum class`, and the AVP value type becomes `BitMask<Enum>` with get/set by
named bit and raw value access. Named `Unsigned32` values may use `*-enumerations.json` catalogs;
they generate an `enum class` used as that AVP's value type, preserving unknown numeric values.

The generated headers are committed in the code repository; do not edit them by hand.
`--check` compares all expected files and fails on missing, changed or stale generated
headers without writing on mismatch.
