# fastDiam grammar generator

This directory is outside the fastDiam code repository. It contains the reviewed source
extract and the deterministic offline generator for the RFC 6733 Diameter Base Protocol and S6a ULR/ULA grammar.

## Sources

`sources/s6a-ulr-ula.md` is the reviewed grammar input: all RFC 6733 AVPs (49), all 14 base message types, and the official CCF blocks from 3GPP TS 29.272 V18.6.0 §7.2.3/§7.2.4 with their transitive AVP/group closure (including Must/May/Should not/Must not flag rules). The enum value catalogue lives in
`sources/s6a-enumerations.json`: source reference, C++ member name, numeric value and
original label for every Enumerated AVP. `Day-Of-Week-Mask` is RFC 5777 Unsigned32, not
an enum. Wildcard `*[AVP]` and Failed-AVP `1*{AVP}` fields are typed as `Repeated<RawAvp>`.
Fixed base messages use `ApplicationId<id>`; messages whose Application-ID comes from the carried application use `AnyApplicationId`.

## Run

From `projects/fast-diam/`:

```powershell
python generator/generate.py          # write fast-diam/{avps,messages}/include/fastdiam/...
python generator/generate.py --check  # fail on drift without writing
python -m unittest discover -s generator -p "test_*.py"
```

The generator uses only the Python standard library; formatting the generated headers
uses the repository `clang-format` (available through the same toolchain as the project checks).
It validates source references, duplicate AVP names/code+vendor pairs, unknown references,
grouped cycles, min/max, message-key uniqueness, mutually exclusive AVP flag columns and
complete, unique enum-value entries before writing anything.

## Output

`--out` is the messages include root (default `fast-diam/messages/include`); `--avps-out` is the
AVP include root (default `fast-diam/avps/include`). Generation writes a deterministic, sorted
set of headers:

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
