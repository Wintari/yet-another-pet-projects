# fastDiam grammar generator

This directory is outside the fastDiam code repository. It contains the reviewed source
extract and the deterministic offline generator for the first S6a ULR/ULA slice.

## Sources

`sources/s6a-ulr-ula.md` is the reviewed grammar input: official CCF blocks from
3GPP TS 29.272 V18.6.0 §7.2.3/§7.2.4 and the AVP catalogue from RFC 6733 and the cited 
TS 29.272 clauses (including AVP Flag rules columns Must/May/Should not/Must not). It is intentionally a narrow first slice: it includes the minimal
ULR/ULA fields exercised by the first round-trip and their grouped closure. Remaining
optional fields of the full TS command definition are outside this iteration.

## Run

From `projects/fast-diam/`:

```powershell
python generator/generate.py          # write fast-diam/generated/include/fastdiam/{avps,messages}/...
python generator/generate.py --check  # fail on drift without writing
python generator/test_flag_rules.py   # unit tests for AVP flag rule validation
python generator/test_generate_files.py # unit tests for generated include dependencies
```

The generator uses only the Python standard library; formatting the generated headers
uses the repository `clang-format` (available through the same toolchain as the project checks).
It validates source references, duplicate AVP names/code+vendor pairs, unknown references,
grouped cycles, min/max, message-key uniqueness and mutually exclusive AVP flag columns before writing anything.

## Output

`--out` is the include root (default `fast-diam/generated/include`). Generation writes a
deterministic, sorted set of headers:

```text
fastdiam/avps/ietf/base.hpp            # RFC 6733 AVP vocabulary (enums, leaf AVPs, Grouped Data)
fastdiam/avps/3gpp/ts29272.hpp         # TS 29.272 AVP vocabulary
fastdiam/messages/3gpp/ts29272/ulr.hpp # UlrData, Ulr
fastdiam/messages/3gpp/ts29272/ula.hpp # UlaData, Ula
```

All generated types live in the flat `namespace fastdiam`; directories are file layout only.
The generator does not emit a registry alias: user code composes it, e.g.
`using S6aRegistry = fastdiam::MessageRegistry<fastdiam::Ula, fastdiam::Ulr>;`.
Message headers include only the AVP vocabulary they need and `fastdiam/core/message.hpp`;
they do not include `decode.hpp` or `encode.hpp`.

The generated headers are committed in the code repository; do not edit them by hand.
`--check` compares all expected files and fails on missing, changed or stale generated
headers without writing on mismatch.