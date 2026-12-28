# fastDiam grammar generator

This directory is outside the fastDiam code repository. It contains the reviewed source
extract and the deterministic offline generator for the RFC 6733 Diameter Base Protocol and S6a ULR/ULA grammar.

## Sources

`sources/*.md` are the reviewed grammar inputs, split by owning specification: `rfc6733.md` (49 AVPs, 14 messages), `ts29272.md` (S6a ULR/ULA plus its TS 29.272 closure), and dependency sources `rfc7683.md`, `rfc8583.md`, `rfc5777.md`, `ts29229.md`. `sources/s6a-enumerations.json` is the reviewed enum-value catalog (source reference, C++ member, numeric value, original label). Wildcard `*[AVP]` and Failed-AVP `1*{AVP}` fields are typed as `Repeated<RawAvp>`. Fixed base messages use `ApplicationId<id>`; messages whose Application-ID comes from the carried application use `AnyApplicationId`.

`sources/*-registry.json` are reference registries (RFC 6733 and TS 29.230) used only for validation, never as grammar input for generated types. They check application IDs, command codes and AVP code/name/type references.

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
complete, unique enum-value entries before writing anything.

## Output

`--out` is the repository root that contains `fastdiam/` (default `fast-diam`). Generation
writes a deterministic, sorted set of headers directly at their final include-relative paths:

```text
fastdiam/avps/rfc6733/avps.hpp             # RFC 6733 AVP vocabulary
fastdiam/avps/ts29272/avps.hpp             # TS 29.272 AVP vocabulary, enums with values
fastdiam/messages/ts29272/ulr.hpp              # UlrData, Ulr
fastdiam/messages/ts29272/ula.hpp              # UlaData, Ula
```

The `avps` module contains one `avps.hpp` per source; the `messages` module contains message
headers per source. All generated types live in the flat
`namespace fastdiam`; directories are file layout only. The generator does not emit a
registry alias: user code composes it, e.g. `using S6aRegistry =
fastdiam::MessageRegistry<fastdiam::Ula, fastdiam::Ulr>;`. Message headers include only the
AVP vocabulary they need and `fastdiam/core/message.hpp`; they do not include `decode.hpp`
or `encode.hpp`.

Wildcard CCF fields (`*[AVP]`, `1*{AVP}`) become `Repeated<RawAvp>`: `extraAvps` in messages, `avps` in groups. `RawAvp` stores code/vendor/flags/value without interpreting the value.

The generated headers are committed in the code repository; do not edit them by hand.
`--check` compares all expected files and fails on missing, changed or stale generated
headers without writing on mismatch.
